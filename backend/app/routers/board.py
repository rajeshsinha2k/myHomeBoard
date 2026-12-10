from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import ActivityLog, HouseholdMember, InventoryItem, RecurringTask, SpaceZone
from ..schemas import (
    BoardOverviewOut,
    InventoryAdjust,
    InventoryItemCreate,
    InventoryItemOut,
    MemberCreate,
    MemberOut,
    TaskComplete,
    TaskCreate,
    TaskOut,
    TaskReassign,
    ZoneCreate,
    ZoneOut,
)

router = APIRouter(prefix="/api", tags=["board"])

def log_activity(db: Session, actor: str, summary: str) -> None:
    db.add(ActivityLog(actor_label=actor, action_summary=summary))

@router.get("/health")
def health_check():
    return {"status": "ok", "app": "myHomeBoard", "version": "1.0.0", "mode": "local-first"}

@router.get("/overview", response_model=BoardOverviewOut)
def get_board_overview(db: Session = Depends(get_db)):
    members = db.query(HouseholdMember).filter(HouseholdMember.is_active.is_(True)).order_by(HouseholdMember.id).all()
    zones = db.query(SpaceZone).order_by(SpaceZone.floor_level, SpaceZone.id).all()
    items = db.query(InventoryItem).order_by(InventoryItem.zone_id, InventoryItem.name).all()
    low_stock = [item for item in items if item.quantity <= item.min_threshold]
    tasks = db.query(RecurringTask).order_by(RecurringTask.status.desc(), RecurringTask.id).all()
    recent_logs = db.query(ActivityLog).order_by(ActivityLog.id.desc()).limit(15).all()
    return BoardOverviewOut(
        members=members,
        zones=zones,
        items=items,
        low_stock_items=low_stock,
        tasks=tasks,
        recent_logs=recent_logs,
    )

@router.post("/members", response_model=MemberOut, status_code=201)
def create_member(payload: MemberCreate, db: Session = Depends(get_db)):
    existing = db.query(HouseholdMember).filter(HouseholdMember.display_label == payload.display_label.strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Member label already exists")
    member = HouseholdMember(
        display_label=payload.display_label.strip(),
        age_group=payload.age_group,
        ui_preference=payload.ui_preference,
    )
    db.add(member)
    log_activity(db, "Household", f"Added household member {member.display_label} ({member.age_group})")
    db.commit()
    db.refresh(member)
    return member

@router.post("/zones", response_model=ZoneOut, status_code=201)
def create_zone(payload: ZoneCreate, db: Session = Depends(get_db)):
    existing = db.query(SpaceZone).filter(SpaceZone.name == payload.name.strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Zone name already exists")
    zone = SpaceZone(
        name=payload.name.strip(),
        zone_type=payload.zone_type,
        floor_level=payload.floor_level,
        description=payload.description.strip(),
        pos_x=payload.pos_x,
        pos_y=payload.pos_y,
        width=payload.width,
        height=payload.height,
    )
    db.add(zone)
    log_activity(db, "Household", f"Created living space zone '{zone.name}' on Floor {zone.floor_level}")
    db.commit()
    db.refresh(zone)
    return zone

@router.post("/items", response_model=InventoryItemOut, status_code=201)
def create_item(payload: InventoryItemCreate, db: Session = Depends(get_db)):
    zone = db.query(SpaceZone).filter(SpaceZone.id == payload.zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Target space zone not found")
    item = InventoryItem(
        zone_id=payload.zone_id,
        name=payload.name.strip(),
        category=payload.category.strip(),
        quantity=payload.quantity,
        min_threshold=payload.min_threshold,
        unit=payload.unit.strip(),
        notes=payload.notes.strip(),
    )
    db.add(item)
    log_activity(db, "Household", f"Added '{item.name}' ({item.quantity} {item.unit}) to {zone.name}")
    db.commit()
    db.refresh(item)
    return item

@router.patch("/items/{item_id}/adjust", response_model=InventoryItemOut)
def adjust_item_quantity(item_id: int, payload: InventoryAdjust, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    new_qty = max(0.0, round(item.quantity + payload.delta, 3))
    item.quantity = new_qty
    verb = "restocked" if payload.delta >= 0 else "used"
    log_activity(db, payload.actor_label, f"{payload.actor_label} {verb} '{item.name}' -> {new_qty} {item.unit}")
    db.commit()
    db.refresh(item)
    return item

@router.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Inventory item not found")
    log_activity(db, "Household", f"Removed '{item.name}' from inventory")
    db.delete(item)
    db.commit()

@router.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    zone = db.query(SpaceZone).filter(SpaceZone.id == payload.zone_id).first()
    if not zone:
        raise HTTPException(status_code=404, detail="Target space zone not found")
    if payload.assigned_member_id is not None:
        member = db.query(HouseholdMember).filter(HouseholdMember.id == payload.assigned_member_id).first()
        if not member:
            raise HTTPException(status_code=404, detail="Assigned household member not found")
    task = RecurringTask(
        zone_id=payload.zone_id,
        assigned_member_id=payload.assigned_member_id,
        title=payload.title.strip(),
        task_kind=payload.task_kind,
        cadence_days=payload.cadence_days,
        effort_weight=payload.effort_weight,
        min_age_group=payload.min_age_group,
        status="pending",
    )
    db.add(task)
    log_activity(db, "Household", f"Scheduled {task.task_kind} '{task.title}' in {zone.name}")
    db.commit()
    db.refresh(task)
    return task

@router.post("/tasks/{task_id}/complete", response_model=TaskOut)
def complete_task(task_id: int, payload: TaskComplete, db: Session = Depends(get_db)):
    task = db.query(RecurringTask).filter(RecurringTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    actor_id = payload.completed_by_member_id or task.assigned_member_id
    actor_label = "Household"
    if actor_id is not None:
        member = db.query(HouseholdMember).filter(HouseholdMember.id == actor_id).first()
        if member:
            member.weekly_effort_points += task.effort_weight
            actor_label = member.display_label
    task.status = "done"
    task.last_completed_at = datetime.now(timezone.utc)
    log_activity(db, actor_label, f"{actor_label} completed '{task.title}' (+{task.effort_weight} effort pts)")
    db.commit()
    db.refresh(task)
    return task

@router.patch("/tasks/{task_id}/reassign", response_model=TaskOut)
def reassign_task(task_id: int, payload: TaskReassign, db: Session = Depends(get_db)):
    task = db.query(RecurringTask).filter(RecurringTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    target_label = "Unassigned"
    if payload.assigned_member_id is not None:
        member = db.query(HouseholdMember).filter(HouseholdMember.id == payload.assigned_member_id).first()
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")
        target_label = member.display_label
    task.assigned_member_id = payload.assigned_member_id
    task.status = "pending"
    log_activity(db, "Household", f"Assigned '{task.title}' to {target_label}")
    db.commit()
    db.refresh(task)
    return task
