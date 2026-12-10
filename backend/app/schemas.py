from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class MemberCreate(BaseModel):
    display_label: str = Field(..., min_length=1, max_length=64)
    age_group: str = Field(default="adult")
    ui_preference: str = Field(default="standard")

class MemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    display_label: str
    age_group: str
    ui_preference: str
    weekly_effort_points: int
    is_active: bool

class ZoneCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    zone_type: str = Field(default="room")
    floor_level: int = Field(default=1, ge=0, le=10)
    description: str = Field(default="", max_length=200)
    pos_x: float = 0.0
    pos_y: float = 0.0
    width: float = 160.0
    height: float = 120.0

class ZoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    zone_type: str
    floor_level: int
    description: str
    pos_x: float
    pos_y: float
    width: float
    height: float

class InventoryItemCreate(BaseModel):
    zone_id: int
    name: str = Field(..., min_length=1, max_length=100)
    category: str = Field(default="general", max_length=50)
    quantity: float = Field(default=1.0, ge=0)
    min_threshold: float = Field(default=1.0, ge=0)
    unit: str = Field(default="units", max_length=24)
    notes: str = Field(default="", max_length=200)

class InventoryAdjust(BaseModel):
    delta: float
    actor_label: str = Field(default="Household")

class InventoryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    zone_id: int
    name: str
    category: str
    quantity: float
    min_threshold: float
    unit: str
    notes: str

class TaskCreate(BaseModel):
    zone_id: int
    assigned_member_id: int | None = None
    title: str = Field(..., min_length=1, max_length=120)
    task_kind: str = Field(default="chore")
    cadence_days: int = Field(default=7, ge=1, le=365)
    effort_weight: int = Field(default=2, ge=1, le=10)
    min_age_group: str = Field(default="child")

class TaskComplete(BaseModel):
    completed_by_member_id: int | None = None

class TaskReassign(BaseModel):
    assigned_member_id: int | None = None

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    zone_id: int
    assigned_member_id: int | None
    title: str
    task_kind: str
    cadence_days: int
    effort_weight: int
    min_age_group: str
    status: str

class ActivityLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    actor_label: str
    action_summary: str
    created_at: datetime

class BoardOverviewOut(BaseModel):
    members: list[MemberOut]
    zones: list[ZoneOut]
    items: list[InventoryItemOut]
    low_stock_items: list[InventoryItemOut]
    tasks: list[TaskOut]
    recent_logs: list[ActivityLogOut]
