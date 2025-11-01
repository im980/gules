from pydantic import BaseModel
from typing import Optional
import datetime

# --- User Schemas ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool

    class Config:
        orm_mode = True

# --- Token Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- Device Schemas ---
class DeviceBase(BaseModel):
    mac_address: str
    ip_address: Optional[str] = None
    hostname: Optional[str] = None
    device_type: Optional[str] = "Unknown"
    status: Optional[str] = "Offline"
    last_seen: Optional[datetime.datetime] = None

class DeviceCreate(DeviceBase):
    pass

class Device(DeviceBase):
    id: int
    limit_upload_kbps: Optional[int] = None
    limit_download_kbps: Optional[int] = None

    class Config:
        orm_mode = True

class LimitUpdateRequest(BaseModel):
    upload_kbps: Optional[int] = None
    download_kbps: Optional[int] = None

# --- AuditLog Schemas ---
class AuditLogBase(BaseModel):
    action: str
    target_type: Optional[str] = None
    target_id: Optional[int] = None
    details: Optional[str] = None

class AuditLogCreate(AuditLogBase):
    user_id: int

class AuditLog(AuditLogBase):
    id: int
    timestamp: datetime.datetime
    user: User

    class Config:
        orm_mode = True
