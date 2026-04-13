from argon2 import PasswordHasher
from datetime import datetime, timezone, timedelta
from .config import setting
from jose import jwt


ph = PasswordHasher()


def hash_password(password: str):
    return ph.hash(password)

def verify_password(plainPassword: str, hashPassword: str):
    try:
        return ph.verify(hashPassword, plainPassword)
    except VerifyMismatchError:
        return False



def create_access_token(email: dict):
    to_encode = email.copy()
    expire_date = datetime.now(timezone.utc) + timedelta(minutes= setting.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire_date})
    return jwt.encode(to_encode, setting.SECRET_KEY, setting.ALGORITHM)


