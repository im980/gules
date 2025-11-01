from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class User(Base):
    """
    User model for authentication.
    Represents an administrator of the NetGuard system.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)

class Device(Base):
    """
    Device model representing a device on the network.
    """
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    mac_address = Column(String, unique=True, index=True, nullable=False)
    ip_address = Column(String, index=True)
    hostname = Column(String)
    device_type = Column(String, default="Unknown")
    status = Column(String, default="Offline")
    last_seen = Column(DateTime, default=datetime.datetime.utcnow)

    # --- Control Fields ---
    limit_upload_kbps = Column(Integer, nullable=True)
    limit_download_kbps = Column(Integer, nullable=True)

class AuditLog(Base):
    """
    AuditLog model for recording all actions taken by a user.
    This is crucial for security and legal compliance.
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String, nullable=False) # e.g., 'USER_LOGIN', 'BLOCK_DEVICE', 'SET_LIMIT'
    target_type = Column(String) # e.g., 'Device', 'User'
    target_id = Column(Integer)
    details = Column(String) # A JSON string or text with more details about the action

    user = relationship("User")
