from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import HouseholdMember, InventoryItem, RecurringTask, SpaceZone
from ..schemas import BoardOverviewOut

router = APIRouter(prefix="/api", tags=["board"])


@router.get("/health")
def health_check():
    return {"status": "ok", "app": "myHomeBoard", "mode": "local-first"}


@router.get("/overview", response_model=BoardOverviewOut)
def get_board_overview(db: Session = Depends(get_db)):
    members = db.query(HouseholdMember).filter(HouseholdMember.is_active.is_(True)).all()
    zones = db.query(SpaceZone).all()
    low_stock = db.query(InventoryItem).filter(InventoryItem.quantity <= InventoryItem.min_threshold).all()
    tasks = db.query(RecurringTask).all()
    return BoardOverviewOut(
        members=members,
        zones=zones,
        low_stock_items=low_stock,
        active_tasks=tasks,
    )
