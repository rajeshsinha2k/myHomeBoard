from sqlalchemy.orm import Session
from .models import HouseholdMember, InventoryItem, RecurringTask, SpaceZone


def seed_initial_household(db: Session) -> None:
    if db.query(HouseholdMember).count() > 0:
        return

    members = [
        HouseholdMember(display_label="Papa", age_group="senior", ui_preference="high_clarity", weekly_effort_points=4),
        HouseholdMember(display_label="Mummy", age_group="adult", ui_preference="standard", weekly_effort_points=6),
        HouseholdMember(display_label="Brother1", age_group="adult", ui_preference="standard", weekly_effort_points=5),
        HouseholdMember(display_label="Sister1", age_group="child", ui_preference="visual_kids", weekly_effort_points=3),
    ]
    db.add_all(members)
    db.flush()

    kitchen = SpaceZone(name="Kitchen & Pantry", zone_type="pantry", floor_level=1, pos_x=20, pos_y=20, width=220, height=150)
    utility = SpaceZone(name="Utility Closet", zone_type="utility", floor_level=1, pos_x=260, pos_y=20, width=160, height=150)
    living = SpaceZone(name="Common Living Room", zone_type="room", floor_level=1, pos_x=20, pos_y=190, width=400, height=160)
    db.add_all([kitchen, utility, living])
    db.flush()

    items = [
        InventoryItem(zone_id=kitchen.id, name="Drinking Water Filter Cartridge", category="appliance", quantity=1, min_threshold=2, unit="units"),
        InventoryItem(zone_id=kitchen.id, name="Whole Wheat Flour", category="staples", quantity=1.5, min_threshold=2.0, unit="kg"),
        InventoryItem(zone_id=utility.id, name="LED Spare Bulbs", category="hardware", quantity=4, min_threshold=2, unit="units"),
    ]
    tasks = [
        RecurringTask(zone_id=kitchen.id, assigned_member_id=members[1].id, title="Check RO Water Purifier Pressure", task_kind="maintenance", cadence_days=14, effort_weight=2, min_age_group="adult"),
        RecurringTask(zone_id=living.id, assigned_member_id=members[3].id, title="Tidy Bookshelf & Board Games", task_kind="chore", cadence_days=3, effort_weight=1, min_age_group="child"),
        RecurringTask(zone_id=utility.id, assigned_member_id=members[0].id, title="Inspect Main Fuse & Inverter Battery", task_kind="maintenance", cadence_days=30, effort_weight=3, min_age_group="adult"),
    ]
    db.add_all(items + tasks)
    db.commit()
