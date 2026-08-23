from pwdlib import PasswordHash
from  datetime import datetime,timedelta
from dotenv import load_dotenv
import os
from jose import JWTError,jwt
from pydantic import EmailStr

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS"))


password_hash = PasswordHash.recommended()

def hash_password(
    password: str
):
    return password_hash.hash(password)



def verify_password(
    password:str,
    hashed_password:str
):
    return password_hash.verify(
        password,
        hashed_password
    )



def create_access_token(
    email: EmailStr
):

    expire = datetime.now() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub":email,
        "exp":expire,
        "type":"access"
    }

    access_token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return access_token



def create_refresh_token(
    email:EmailStr
):
    expire = datetime.now() + timedelta(
        days = REFRESH_TOKEN_EXPIRE_DAYS
    )

    payload= {
        "sub":email,
        "exp":expire,
        "type":"refresh"
    }

    refresh_token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return refresh_token



def verify_token(
    token: str
):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload
    except JWTError:
         
         return None