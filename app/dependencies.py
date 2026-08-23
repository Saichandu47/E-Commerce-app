from app.database import SessionLocal
from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.security import verify_token
from app.models import User
from sqlalchemy import select
from app.schemas import UserRole


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



security =  HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    email = payload["sub"]

    stmt = select(User).where(
        User.email == email
    )

    db_user = db.scalar(stmt)

    if db_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )


    return db_user





def get_current_admin(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials

    payload = verify_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    email = payload["sub"]

    stmt = select(User).where(
        User.email == email
    )

    db_user = db.scalar(stmt)

    if db_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )


    if db_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=400,
            detail="Only admins are alllowed."
        )


    return db_user


