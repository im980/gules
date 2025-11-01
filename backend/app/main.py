from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta

from . import models, schemas, auth
from .database import engine, get_db

# This line creates the database tables if they don't exist
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NetGuard API",
    description="API for managing LAN/Wi-Fi devices.",
    version="0.1.0",
)

# --- Create a default user on startup (for demo purposes) ---
@app.on_event("startup")
def create_default_user():
    db = next(get_db())
    user = db.query(models.User).filter(models.User.username == "admin").first()
    if not user:
        hashed_password = auth.get_password_hash("admin")
        db_user = models.User(username="admin", hashed_password=hashed_password)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)


@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me/", response_model=schemas.User)
async def read_users_me(current_user: schemas.User = Depends(auth.get_current_user)):
    return current_user

from .network import scanner

from .drivers import linux_tc

@app.get("/api/devices", response_model=list[schemas.Device])
async def read_devices(
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    """
    Scans the network, syncs with the database, and returns the list of all known devices.
    """
    try:
        scanned_devices = scanner.get_network_devices("192.168.1.0/24")
        scanned_macs = {dev.mac_address for dev in scanned_devices}

        # Update or create devices in DB
        for scanned_device in scanned_devices:
            db_device = db.query(models.Device).filter(models.Device.mac_address == scanned_device.mac_address).first()
            if db_device:
                # Update existing device
                db_device.ip_address = scanned_device.ip_address
                db_device.hostname = scanned_device.hostname
                db_device.last_seen = datetime.utcnow()
                db_device.status = "Online" # Or check if it's blocked
            else:
                # Add new device
                new_device = models.Device(**scanned_device.dict(), last_seen=datetime.utcnow(), status="Online")
                db.add(new_device)

        # Mark devices that are no longer found as 'Offline'
        all_db_devices = db.query(models.Device).all()
        for db_device in all_db_devices:
            if db_device.mac_address not in scanned_macs:
                db_device.status = "Offline"

        db.commit()

        # Return all devices from the database
        return db.query(models.Device).all()

    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Permission denied for network scan. Please run the server with root privileges (sudo).",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during network scan: {e}",
        )

# --- Helper function to get a device ---
def get_device(device_id: int, db: Session):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    if not device.ip_address:
        raise HTTPException(status_code=400, detail="Device does not have an IP address assigned")
    return device


@app.post("/api/devices/{device_id}/block", response_model=schemas.Device)
async def block_device_endpoint(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    device = get_device(device_id, db)
    if linux_tc.block_device(device.ip_address):
        device.status = "Blocked"
        db.commit()
        # Log the action
        log = models.AuditLog(user_id=current_user.id, action="BLOCK_DEVICE", target_type="Device", target_id=device.id)
        db.add(log)
        db.commit()
        return device
    raise HTTPException(status_code=500, detail="Failed to block device using iptables.")


@app.delete("/api/devices/{device_id}/block", response_model=schemas.Device)
async def unblock_device_endpoint(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    device = get_device(device_id, db)
    if linux_tc.unblock_device(device.ip_address):
        device.status = "Online" # Or its previous state before blocking
        db.commit()
        # Log the action
        log = models.AuditLog(user_id=current_user.id, action="UNBLOCK_DEVICE", target_type="Device", target_id=device.id)
        db.add(log)
        db.commit()
        return device
    raise HTTPException(status_code=500, detail="Failed to unblock device using iptables.")


@app.post("/api/devices/{device_id}/limit", response_model=schemas.Device)
async def set_device_limit(
    device_id: int,
    limits: schemas.LimitUpdateRequest,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    device = get_device(device_id, db)
    linux_tc.apply_speed_limit(device.ip_address, limits.download_kbps, limits.upload_kbps)
    device.limit_upload_kbps = limits.upload_kbps
    device.limit_download_kbps = limits.download_kbps
    db.commit()
    # Log the action
    log_details = f"Upload: {limits.upload_kbps} kbps, Download: {limits.download_kbps} kbps"
    log = models.AuditLog(user_id=current_user.id, action="SET_LIMIT", target_type="Device", target_id=device.id, details=log_details)
    db.add(log)
    db.commit()
    return device


@app.delete("/api/devices/{device_id}/limit", response_model=schemas.Device)
async def remove_device_limit(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: schemas.User = Depends(auth.get_current_user)
):
    device = get_device(device_id, db)
    linux_tc.remove_speed_limit(device.ip_address)
    device.limit_upload_kbps = None
    device.limit_download_kbps = None
    db.commit()
    # Log the action
    log = models.AuditLog(user_id=current_user.id, action="REMOVE_LIMIT", target_type="Device", target_id=device.id)
    db.add(log)
    db.commit()
    return device


@app.get("/")
async def read_root():
    return {"message": "Welcome to NetGuard API"}
