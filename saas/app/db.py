"""Persistance SQLAlchemy — isolation stricte par tenant_id."""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./cloudcost.db")
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, future=True, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    pass


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    candidate = hash_password(password, salt)
    return hmac.compare_digest(candidate, stored)


class Tenant(Base):
    __tablename__ = "tenants"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    users: Mapped[list["User"]] = relationship(back_populates="tenant")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("tenant_id", "email", name="uq_user_tenant_email"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), index=True)
    email: Mapped[str] = mapped_column(String(255), index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), default="member")
    tenant: Mapped[Tenant] = relationship(back_populates="users")


class TcoEstimate(Base):
    __tablename__ = "tco_estimates"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    scenario_id: Mapped[str] = mapped_column(String(8))
    hourly_rate: Mapped[float] = mapped_column(Float)
    payload_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class InventoryItem(Base):
    __tablename__ = "inventory_items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id"), index=True)
    name: Mapped[str] = mapped_column(String(128))
    kind: Mapped[str] = mapped_column(String(64))
    vcpu: Mapped[float] = mapped_column(Float, default=0)
    ram_gb: Mapped[float] = mapped_column(Float, default=0)
    storage_gb: Mapped[float] = mapped_column(Float, default=0)
    monthly_cost_eur: Mapped[float] = mapped_column(Float, default=0)
    notes: Mapped[str] = mapped_column(Text, default="")


class SurveyResponse(Base):
    __tablename__ = "survey_responses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    anonymous_id: Mapped[str] = mapped_column(String(32), index=True)
    payload_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    is_pretest: Mapped[bool] = mapped_column(Boolean, default=False)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tenant_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    actor: Mapped[str] = mapped_column(String(255), default="system")
    action: Mapped[str] = mapped_column(String(128))
    detail: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


def init_db() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(Tenant).limit(1)):
            return
        campus_a = Tenant(slug="campus-a", name="Campus A — CloudCost Lab")
        campus_b = Tenant(slug="campus-b", name="Campus B — CloudCost Lab")
        db.add_all([campus_a, campus_b])
        db.flush()
        db.add_all(
            [
                User(
                    tenant_id=campus_a.id,
                    email="alice@campus-a.local",
                    password_hash=hash_password("DemoPass123!"),
                    role="admin",
                ),
                User(
                    tenant_id=campus_a.id,
                    email="claire@campus-a.local",
                    password_hash=hash_password("DemoPass123!"),
                    role="member",
                ),
                User(
                    tenant_id=campus_b.id,
                    email="bob@campus-b.local",
                    password_hash=hash_password("DemoPass123!"),
                    role="admin",
                ),
            ]
        )
        db.add_all(
            [
                InventoryItem(
                    tenant_id=campus_a.id,
                    name="iaas-compute-lab",
                    kind="compute",
                    vcpu=1,
                    ram_gb=1,
                    storage_gb=20,
                    monthly_cost_eur=0,
                    notes="Instance de laboratoire locale (responsabilité IaaS)",
                ),
                InventoryItem(
                    tenant_id=campus_a.id,
                    name="pgdata-volume",
                    kind="storage",
                    storage_gb=10,
                    monthly_cost_eur=0,
                    notes="Volume persistant PostgreSQL",
                ),
                InventoryItem(
                    tenant_id=campus_b.id,
                    name="campus-b-sandbox",
                    kind="compute",
                    vcpu=2,
                    ram_gb=4,
                    storage_gb=80,
                    monthly_cost_eur=16.99,
                    notes="Tenant isolé — tarif public Hetzner CPX22, 16,99 € HT/mois (https://www.hetzner.com/cloud/regular-performance/, relevé 2026-12-21)",
                ),
            ]
        )
        db.add(AuditLog(action="seed", detail="Tenants campus-a et campus-b initialisés"))
        db.commit()
