from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from src.config import Settings
from src.employees.service import get_by_name
from ..employees.models import Employee
from src.auth.exceptions import InvalidCredentialsException, InactiveUserException
from .hashing import verify_password
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from src.dependencies import get_db

from .schemas import TokenData, LoginResponse

settings = Settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def authenticate_user(emp_name: str, password: str, db: Session):
    emp = get_by_name(emp_name, db)
    if not emp:
        return False
    if not verify_password(password, emp.emp_password):
        return False
    return emp


def sing_in(emp: Employee) -> LoginResponse:
    if isinstance(emp, Employee):
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(data={"sub": emp.emp_name}, expires_delta=access_token_expires)
        refresh_token_expires = timedelta(minutes=settings.refresh_token_expire_minutes)
        refresh_token = create_refresh_token(data={"sub": emp.emp_name}, expires_delta=refresh_token_expires)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "type": "bearer",
        }
    else:
        raise InvalidCredentialsException()  #


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.refresh_token_expire_minutes)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Employee | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        emp_name: str = payload.get("sub")
        token_type: str = payload.get("type")
        if emp_name is None or token_type is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        if token_type != "access":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
        token_data = TokenData(username=emp_name, type=token_type)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    emp = get_by_name(emp_name=token_data.username, db=db)
    if emp is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return emp


async def get_active_user(current_user: Employee = Depends(get_current_user)):
    if current_user is None:
        raise InactiveUserException()
    return current_user