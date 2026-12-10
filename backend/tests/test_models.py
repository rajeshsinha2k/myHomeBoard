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


def test_health_and_seeded_overview():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_initial_household(db)
    db.close()

    client = TestClient(app)
    res_health = client.get("/api/health")
    assert res_health.status_code == 200
    assert res_health.json()["app"] == "myHomeBoard"

    res_overview = client.get("/api/overview")
    assert res_overview.status_code == 200
    data = res_overview.json()
    assert len(data["members"]) == 4
    assert len(data["zones"]) == 3
    assert len(data["low_stock_items"]) == 2
