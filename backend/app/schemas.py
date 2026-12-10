from pydantic import BaseModel, ConfigDict


class MemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    display_label: str
    age_group: str
    ui_preference: str
    weekly_effort_points: int


class ZoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    zone_type: str
    floor_level: int
    pos_x: float
    pos_y: float
    width: float
    height: float


class InventoryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    zone_id: int
    name: str
    category: str
    quantity: float
    min_threshold: float
    unit: str


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    zone_id: int
    assigned_member_id: int | None
    title: str
    task_kind: str
    cadence_days: int
    effort_weight: int
    status: str


class BoardOverviewOut(BaseModel):
    members: list[MemberOut]
    zones: list[ZoneOut]
    low_stock_items: list[InventoryItemOut]
    active_tasks: list[TaskOut]
