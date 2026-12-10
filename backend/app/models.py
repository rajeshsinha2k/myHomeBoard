from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from .database import Base

def utc_now():
    return datetime.now(timezone.utc)

class HouseholdMember(Base):
    __tablename__ = "household_members"

    id = Column(Integer, primary_key=True, index=True)
    display_label = Column(String(64), unique=True, nullable=False)
    age_group = Column(String(32), nullable=False, default="adult")  # child, teen, adult, senior
    ui_preference = Column(String(32), nullable=False, default="standard")  # standard, high_clarity, visual_kids
    weekly_effort_points = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, default=True)

class SpaceZone(Base):
    __tablename__ = "space_zones"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(80), unique=True, nullable=False)
    zone_type = Column(String(40), nullable=False, default="room")  # room, pantry, storage, utility
    floor_level = Column(Integer, nullable=False, default=1)
    description = Column(String(200), nullable=False, default="")
    pos_x = Column(Float, nullable=False, default=0.0)
    pos_y = Column(Float, nullable=False, default=0.0)
    width = Column(Float, nullable=False, default=160.0)
    height = Column(Float, nullable=False, default=120.0)

    items = relationship("InventoryItem", back_populates="zone", cascade="all, delete-orphan")
    tasks = relationship("RecurringTask", back_populates="zone", cascade="all, delete-orphan")

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("space_zones.id"), nullable=False)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False, default="general")
    quantity = Column(Float, nullable=False, default=1.0)
    min_threshold = Column(Float, nullable=False, default=1.0)
    unit = Column(String(24), nullable=False, default="units")
    notes = Column(String(200), nullable=False, default="")
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    zone = relationship("SpaceZone", back_populates="items")

class RecurringTask(Base):
    __tablename__ = "recurring_tasks"

    id = Column(Integer, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("space_zones.id"), nullable=False)
    assigned_member_id = Column(Integer, ForeignKey("household_members.id"), nullable=True)
    title = Column(String(120), nullable=False)
    task_kind = Column(String(32), nullable=False, default="chore")  # chore, maintenance
    cadence_days = Column(Integer, nullable=False, default=7)
    effort_weight = Column(Integer, nullable=False, default=2)
    min_age_group = Column(String(32), nullable=False, default="child")
    status = Column(String(32), nullable=False, default="pending")  # pending, done, overdue
    last_completed_at = Column(DateTime, nullable=True)

    zone = relationship("SpaceZone", back_populates="tasks")
    assignee = relationship("HouseholdMember")

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_label = Column(String(64), nullable=False, default="Household")
    action_summary = Column(String(240), nullable=False)
    created_at = Column(DateTime, default=utc_now)

class SyncEvent(Base):
    __tablename__ = "sync_events"

    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(String(64), nullable=False)
    hlc_timestamp = Column(String(64), nullable=False, index=True)
    entity_type = Column(String(48), nullable=False)
    entity_id = Column(Integer, nullable=False)
    operation = Column(String(24), nullable=False)
    payload_json = Column(Text, nullable=False)
