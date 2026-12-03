
from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    ForeignKey, DateTime, Numeric, JSON,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superadmin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    memberships = relationship("Membership", back_populates="user")


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    plan = Column(String(30), default="free")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    memberships = relationship(
        "Membership", back_populates="organization"
    )


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    organization_id = Column(
        Integer, ForeignKey("organizations.id"), nullable=False
    )
    role = Column(String(30), default="owner")

    __table_args__ = (
        UniqueConstraint(
            "user_id", "organization_id",
            name="uq_user_organization"
        ),
    )

    user = relationship("User", back_populates="memberships")
    organization = relationship(
        "Organization", back_populates="memberships"
    )


class BotProduct(Base):
    __tablename__ = "bot_products"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(120), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    billing_period = Column(String(20), default="monthly")
    features = Column(JSON, nullable=False, default=list)
    image_url = Column(String(500))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BotOrder(Base):
    __tablename__ = "bot_orders"

    id = Column(Integer, primary_key=True)
    organization_id = Column(
        Integer, ForeignKey("organizations.id"), nullable=False
    )
    product_id = Column(
        Integer, ForeignKey("bot_products.id"), nullable=False
    )
    status = Column(String(30), default="pending")
    price_at_purchase = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True)
    organization_id = Column(
        Integer, ForeignKey("organizations.id"), nullable=False
    )
    plan = Column(String(30), nullable=False)
    status = Column(String(30), default="pending")
    price = Column(Numeric(10, 2), nullable=False)
    started_at = Column(DateTime(timezone=True))
    expires_at = Column(DateTime(timezone=True))
