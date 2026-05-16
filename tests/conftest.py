import os
import sys
from pathlib import Path

os.environ.setdefault("INVENTORY_DB_URL", "sqlite:///./test.db")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_MINUTES", "43200")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pytest
from fastapi.testclient import TestClient

from src.api import app
from src.auth.hashing import get_password_hash
from src.database.core import Base, SessionLocal, engine
from src.employees.models import Employee


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def admin_user(db_session):
    db_session.query(Employee).delete()
    db_session.commit()
    user = Employee(
        emp_name="admin",
        emp_first_name="Admin",
        emp_last_name="User",
        is_admin=True,
        emp_phone_number="000000000",
        emp_email="admin@example.com",
        emp_password=get_password_hash("Password1!"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def client():
    return TestClient(app)
