from sqlalchemy.orm import Session
from .models import ActivityLog, HouseholdMember, InventoryItem, RecurringTask, SpaceZone

def seed_initial_household(db: Session) -> None:
    if db.query(HouseholdMember).count() > 0:
        return

    members = [
        HouseholdMember(display_label="Papa", age_group="senior", ui_preference="high_clarity", weekly_effort_points=5),
        HouseholdMember(display_label="Mummy", age_group="adult", ui_preference="standard", weekly_effort_points=7),
        HouseholdMember(display_label="Brother1", age_group="adult", ui_preference="standard", weekly_effort_points=6),
        HouseholdMember(display_label="Sister1", age_group="child", ui_preference="visual_kids", weekly_effort_points=4),
    ]
    db.add_all(members)
    db.flush()

    kitchen = SpaceZone(
        name="Kitchen & Pantry",
        zone_type="pantry",
        floor_level=1,
        description="Main dry goods shelves, spice rack, and drinking water station",
        pos_x=20,
        pos_y=20,
        width=230,
        height=150,
    )
    utility = SpaceZone(
        name="Utility & Tool Closet",
        zone_type="utility",
        floor_level=1,
        description="Inverter backup, spare bulbs, plumbing tape, and cleaning supplies",
        pos_x=270,
        pos_y=20,
        width=180,
        height=150,
    )
    living = SpaceZone(
        name="Common Living Room",
        zone_type="room",
        floor_level=1,
        description="Shared family seating, bookshelf, board games, and first-aid kit",
        pos_x=20,
        pos_y=190,
        width=430,
        height=160,
    )
    terrace = SpaceZone(
        name="Balcony & Plant Corner",
        zone_type="storage",
        floor_level=2,
        description="Potted herbs, watering cans, and seasonal storage bins",
        pos_x=20,
        pos_y=370,
        width=210,
        height=120,
    )
    db.add_all([kitchen, utility, living, terrace])
    db.flush()

    items = [
        InventoryItem(zone_id=kitchen.id, name="Drinking Water Filter Cartridge", category="appliance", quantity=1, min_threshold=2, unit="units", notes="Replace every 6 months"),
        InventoryItem(zone_id=kitchen.id, name="Whole Wheat Flour", category="staples", quantity=1.5, min_threshold=2.0, unit="kg", notes="Keep airtight container sealed"),
        InventoryItem(zone_id=kitchen.id, name="Cooking Oil", category="staples", quantity=3.0, min_threshold=1.5, unit="liters", notes="Stored in lower pantry cabinet"),
        InventoryItem(zone_id=utility.id, name="LED Spare Bulbs (9W)", category="hardware", quantity=4, min_threshold=2, unit="units", notes="Warm white pin-type"),
        InventoryItem(zone_id=utility.id, name="AA Alkaline Batteries", category="hardware", quantity=2, min_threshold=4, unit="cells", notes="For wall clocks and remotes"),
        InventoryItem(zone_id=living.id, name="Basic First-Aid Bandages", category="household", quantity=12, min_threshold=10, unit="strips", notes="Top shelf of hallway cabinet"),
        InventoryItem(zone_id=terrace.id, name="Organic Potting Soil", category="garden", quantity=5.0, min_threshold=3.0, unit="kg", notes="Waterproof bin near railing"),
    ]
    tasks = [
        RecurringTask(zone_id=kitchen.id, assigned_member_id=members[1].id, title="Check RO Water Purifier Pressure", task_kind="maintenance", cadence_days=14, effort_weight=2, min_age_group="adult", status="pending"),
        RecurringTask(zone_id=kitchen.id, assigned_member_id=members[2].id, title="Wipe Pantry Shelves & Check Expiry Dates", task_kind="chore", cadence_days=7, effort_weight=3, min_age_group="teen", status="pending"),
        RecurringTask(zone_id=living.id, assigned_member_id=members[3].id, title="Tidy Bookshelf & Board Games", task_kind="chore", cadence_days=3, effort_weight=1, min_age_group="child", status="pending"),
        RecurringTask(zone_id=utility.id, assigned_member_id=members[0].id, title="Inspect Main Fuse & Inverter Battery Water", task_kind="maintenance", cadence_days=30, effort_weight=3, min_age_group="adult", status="pending"),
        RecurringTask(zone_id=terrace.id, assigned_member_id=members[3].id, title="Water Balcony Herbs & Check Drain Grate", task_kind="chore", cadence_days=2, effort_weight=1, min_age_group="child", status="pending"),
    ]
    logs = [
        ActivityLog(actor_label="Mummy", action_summary="Initialized household pantry and utility inventory baseline"),
        ActivityLog(actor_label="Papa", action_summary="Verified inverter maintenance schedule for Utility & Tool Closet"),
    ]
    db.add_all(items + tasks + logs)
    db.commit()
