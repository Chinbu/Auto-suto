import enum
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Float,
    BigInteger,
    Text,
    Enum
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class AdminRole(enum.Enum):
    owner = "owner"
    admin = "admin"
    moderator = "moderator"

class ShortenerPolicy(enum.Enum):
    one = "one"
    both = "both"

class ShortenerType(enum.Enum):
    A = "A"
    B = "B"

class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger, primary_key=True, index=True)  # Telegram User ID
    username = Column(String, unique=True, nullable=True)
    first_name = Column(String)
    last_name = Column(String, nullable=True)
    is_premium = Column(Boolean, default=False)
    premium_until = Column(DateTime, nullable=True)
    is_banned = Column(Boolean, default=False)
    join_date = Column(DateTime, server_default=func.now())
    last_seen = Column(DateTime, onupdate=func.now(), server_default=func.now())

    admin_info = relationship("Admin", back_populates="user", uselist=False)
    verifications = relationship("ShortenerVerification", back_populates="user")
    premium_subscriptions = relationship("PremiumUser", back_populates="user")
    logs = relationship("Log", back_populates="user")

class Admin(Base):
    __tablename__ = "admins"
    user_id = Column(BigInteger, ForeignKey("users.id"), primary_key=True)
    role = Column(Enum(AdminRole), nullable=False)

    user = relationship("User", back_populates="admin_info")
    added_files = relationship("File", back_populates="added_by_admin")
    approved_payments = relationship("PremiumUser", back_populates="approved_by_admin")

class Group(Base):
    __tablename__ = "groups"
    id = Column(BigInteger, primary_key=True, index=True) # Telegram Group ID
    title = Column(String, nullable=False)
    shortener_policy = Column(Enum(ShortenerPolicy), default=ShortenerPolicy.both)
    force_subscribe_enabled = Column(Boolean, default=True)

class File(Base):
    __tablename__ = "files"
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(String, unique=True, nullable=False, index=True)
    file_name = Column(String)
    file_type = Column(String) # e.g., 'video', 'document', 'audio'
    caption = Column(Text, nullable=True)
    rights_confirmed = Column(Boolean, default=False, nullable=False)
    added_by_id = Column(BigInteger, ForeignKey("admins.user_id"))
    add_date = Column(DateTime, server_default=func.now())

    added_by_admin = relationship("Admin", back_populates="added_files")

class ShortenerVerification(Base):
    __tablename__ = "shortener_verifications"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    shortener = Column(Enum(ShortenerType), nullable=False)
    verified_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="verifications")

class PremiumPlan(Base):
    __tablename__ = "premium_plans"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, unique=True, nullable=False)
    price = Column(Float, nullable=False)
    valid_days = Column(Integer, nullable=False)

    subscriptions = relationship("PremiumUser", back_populates="plan")

class PremiumUser(Base):
    __tablename__ = "premium_users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("premium_plans.id"), nullable=False)
    start_date = Column(DateTime, server_default=func.now())
    end_date = Column(DateTime, nullable=False)
    payment_id = Column(String, nullable=True)
    approved_by_id = Column(BigInteger, ForeignKey("admins.user_id"), nullable=False)

    user = relationship("User", back_populates="premium_subscriptions")
    plan = relationship("PremiumPlan", back_populates="subscriptions")
    approved_by_admin = relationship("Admin", back_populates="approved_payments")

class Log(Base):
    __tablename__ = "logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    action = Column(String, nullable=False) # e.g., 'search', 'verify_A', 'premium_approved'
    details = Column(JSONB, nullable=True)
    timestamp = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="logs")
