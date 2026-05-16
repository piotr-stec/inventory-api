from src.auth.hashing import get_password_hash
from src.config import Settings
from src.database.core import SessionLocal
from src.employees.models import Employee


def seed_admin_user():
    settings = Settings()
    if not settings.admin_create_enabled:
        return
    if not settings.admin_username or not settings.admin_password:
        return

    session = SessionLocal()
    try:
        existing = session.query(Employee).filter_by(emp_name=settings.admin_username).first()
        if existing:
            return
        admin_user = Employee(
            emp_name=settings.admin_username,
            emp_first_name=settings.admin_first_name,
            emp_last_name=settings.admin_last_name,
            is_admin=True,
            emp_phone_number=settings.admin_phone_number,
            emp_email=settings.admin_email,
            emp_password=get_password_hash(settings.admin_password),
        )
        session.add(admin_user)
        session.commit()
    finally:
        session.close()
