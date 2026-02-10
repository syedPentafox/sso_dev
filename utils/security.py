from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from jose import jwt
import os
import hashlib
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-should-be-in-env")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password, hashed_password):
    """
    Compare the password provided by the user and hashed password stored in db and verifies its authenticity
    :param plain_password: un-hashed password provided by the user while logging in
    :param hashed_password: hashed password that was stored during user signup
    :return: True in case of match; False when unmatched
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password):
    """
    hash a password coming from the user
    :param password: Provided by the user
    :return: Hashed password
    """
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
