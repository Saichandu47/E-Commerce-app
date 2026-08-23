from fastapi import APIRouter,Depends
from app.schemas import Register,RegisterResponse,Login,RefreshToken,UpdateRole
from app.dependencies import get_db,get_current_user,get_current_admin
from sqlalchemy.orm import Session
from app.models import User,UserRole
from sqlalchemy import select
from fastapi import HTTPException,Request
from app.security import hash_password,verify_password,create_refresh_token,create_access_token,verify_token
from datetime import datetime
import secrets
from app.redis_client import redis_client
from pydantic import EmailStr
import os
from app.utils.email import send_verification_email



router = APIRouter(
    prefix="/authentication",
    tags=["Authentication"]
)


@router.post("/register",response_model=RegisterResponse)
def register_user(
    user: Register,
    db: Session =  Depends(get_db)
):
    stmt = select(User).where(
    User.email == user.email
    )

    existing = db.scalar(stmt)

    if existing:
        raise HTTPException(
            status_code=400,
            detail="user aldready exists"
        )

    hash = hash_password(user.password)

    db_user = User(
        name = user.name,
        email = user.email,
        phone = user.phone,
        role = UserRole.CUSTOMER,
        password_hash = hash,
        profile_image = user.profile_image,
    )

    db.add(db_user)

    db.commit()

    db.refresh(db_user)

    token = secrets.token_urlsafe(32)

    redis_client.setex(
        f"verify:{token}",
        60 * 15,
        db_user.id
    )

    link = (
    f"{os.getenv('APP_URL')}"
    f"/authentication/verify-email?token={token}"
    )
    send_verification_email(
    email=db_user.email,
    verification_link=link
    )

    return db_user




@router.get("/verify-email")
def verify_email(
    token:str,
    db: Session = Depends(get_db)
):

    user_id = redis_client.get(f"verify:{token}")

    if user_id is None:

        raise HTTPException(
            status_code=400,
            detail="Invalid Token"
        )


    stmt = select(User).where(
    User.id == int(user_id)
    )

    db_user = db.scalar(stmt)
    db_user.is_verified = True

    db.commit()
    db.refresh(db_user)

    redis_client.delete(f"verify:{token}")

    return {
        "message":"Email verified successfully."
    }




@router.post("/login")
def login(
    user: Login,
    request:Request,
    db:Session = Depends(get_db)
):

    ip = request.client.host

    key = f"login:{ip}"

    count = redis_client.incr(key)

    if count == 1:
        redis_client.expire(key,60)

    if count > 5:
        raise HTTPException(
            status_code = 429,
            detail = "Too many requests"
        )
    

    stmt = select(User).where(
        User.email == user.email
    )

    db_user = db.scalar(stmt)

    if db_user is None:
        raise HTTPException(
            status_code=400,
            detail="user not registered"
        )

    verify = verify_password(
        user.password,
        db_user.password_hash
    )

    if not verify:

        raise HTTPException(
            status_code=401,
            detail="incorrect password"
        )

    if not db_user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email not verified"
        )

    access_token = create_access_token(user.email)

    refresh_token = create_refresh_token(user.email)

    redis_client.setex(
        f"refresh:{refresh_token}",
        60 * 60 * 24 * 7,
        db_user.id
    )

    return {
        "access_token":access_token,
        "refresh_token":refresh_token,
        "token_type":"bearer"
    }





    
@router.post("/resend-verification")
def resend_verification(
    email:EmailStr,
    db: Session = Depends(get_db)
):

    stmt = select(User).where(
        User.email == email
    )

    db_user = db.scalar(stmt)

    if db_user is None:
        raise HTTPException(
            status_code=404,
            detail="User not Found"
        )

    if db_user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email is aldready veerified."
        )

    token = secrets.token_urlsafe(32)

    redis_client.setex(
    f"verify:{token}",
    60 * 15,
    db_user.id
    )

    link = (
    f"{os.getenv('APP_URL')}"
    f"/authentication/verify-email?token={token}"
    )

    send_verification_email(
    email=db_user.email,
    verification_link=link
    )

    return {
    "message": "Verification email sent successfully."
    }






@router.post("/refresh")
def refresh_token(
    data: RefreshToken,
    db:Session=Depends(get_db),
    current_user = Depends(get_current_user)
    ):

    payload = verify_token(data.refresh_token)

    if payload is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid Refresh Token"
        )

    if payload["type"] != "refresh":

        raise HTTPException(
            status_code=401,
            detail="Refresh Token Required"
        )

    key =f"refresh:{data.refresh_token}"

    if not redis_client.exists(key):
        raise HTTPException(
            status_code=401,
            detail="Invalid Refresh Token"
        )

    redis_client.delete(
        key
    )

    new_refresh = create_refresh_token(
        payload["sub"]
    )

    stmt = select(User).where(
        User.email == payload["sub"]
    )

    db_user = db.scalar(stmt)

    redis_client.setex(
        f"refresh:{new_refresh}",
        7*24*60*60,
        db_user.id
    )

    access_token = create_access_token(
        payload["sub"]
    )

    return {
        "access_token": access_token,
        "refresh_token": new_refresh
    }






@router.post("/logout")
def logout(
    refresh_token: str,
    current_user = Depends(get_current_user)
):
    payload = verify_token(refresh_token)

    if payload is None:

        raise HTTPException(
            status_code=401,
            detail="Invalid Refresh Token"
        )

    redis_client.delete(
        f"refresh:{refresh_token}"
    )

    return {
        "message": "Logged out successfully."
    }

   


@router.patch("/users/{id}/role")
def update_role(
    update: UpdateRole,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    if admin is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid request."
        )

    if admin.id == id:
        raise HTTPException(
            status_code=400,
            detail="cannot change role yourself."
        )

    stmt = select(User).where(
        User.id == id
    )

    db_user = db.scalar(stmt)

    if db_user is None:
        raise HTTPException(
            status_code=400,
            detail="User not found."
        )

    db_user.role = update.role

    return {
        "Succesfully updated."
    }


    

    

    



