import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.seed import seed_initial_household

TEST_DB_URL = "sqlite:///./test_homeboard.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_initial_household(db)
    db.close()
    yield

def test_overview_seeded_data():
    client = TestClient(app)
    res = client.get("/api/overview")
    assert res.status_code == 200
    data = res.json()
    assert len(data["members"]) == 4
    assert len(data["zones"]) == 4
    assert len(data["items"]) == 7
    assert len(data["low_stock_items"]) == 3

def test_create_zone_and_inventory_adjustments():
    client = TestClient(app)
    z_res = client.post("/api/zones", json={
        "name": "Study & Desk Corner",
        "zone_type": "room",
        "floor_level": 1,
        "description": "Shared desk and printer supplies"
    })
    assert z_res.status_code == 201
    zone_id = z_res.json()["id"]

    i_res = client.post("/api/items", json={
        "zone_id": zone_id,
        "name": "A4 Printer Paper",
        "category": "stationery",
        "quantity": 1,
        "min_threshold": 2,
        "unit": "reams"
    })
    assert i_res.status_code == 201
    item_id = i_res.json()["id"]

    adj_res = client.patch(f"/api/items/{item_id}/adjust", json={"delta": 3, "actor_label": "Brother1"})
    assert adj_res.status_code == 200
    assert adj_res.json()["quantity"] == 4.0

    del_res = client.delete(f"/api/items/{item_id}")
    assert del_res.status_code == 204

def test_task_completion_awards_effort_points_and_reassignment():
    client = TestClient(app)
    overview = client.get("/api/overview").json()
    sister = next(m for m in overview["members"] if m["display_label"] == "Sister1")
    task = next(t for t in overview["tasks"] if t["assigned_member_id"] == sister["id"])

    comp_res = client.post(f"/api/tasks/{task['id']}/complete", json={"completed_by_member_id": sister["id"]})
    assert comp_res.status_code == 200
    assert comp_res.json()["status"] == "done"

    updated = client.get("/api/overview").json()
    updated_sister = next(m for m in updated["members"] if m["id"] == sister["id"])
    assert updated_sister["weekly_effort_points"] == sister["weekly_effort_points"] + task["effort_weight"]

    re_res = client.patch(f"/api/tasks/{task['id']}/reassign", json={"assigned_member_id": overview["members"][0]["id"]})
    assert re_res.status_code == 200
    assert re_res.json()["status"] == "pending"
