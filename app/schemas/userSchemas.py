from pydantic import BaseModel, EmailStr, ConfigDict
from app.models.models import UserRole

class User(BaseModel):
    full_name: str
    email: EmailStr
    role : UserRole = UserRole.CANDIDATE

class UserCreate(User):
    hashed_password: str

class UserOut(User):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
