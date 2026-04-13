from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.models import User
from app.schemas.userSchemas import UserCreate, UserOut
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from jose import JWTError, jwt
from app.core.config import setting



auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/signup", response_model=UserOut)
async def create_user( user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    query = select(User).where(User.email == user_data.email)
    result = await db.execute(query)

    if result.scalars().first():
        raise HTTPException(status_code=400, detail="User already Register")
    
    new_user = User(
        email = user_data.email,
        full_name = user_data.full_name,
        hashed_password = hash_password(user_data.hashed_password),
        role = user_data.role
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user




@auth_router.post("/login")
async def login(db:AsyncSession = Depends(get_db), form_date : OAuth2PasswordRequestForm = Depends()):
    query = select(User).where(User.email == form_date.username)
    result = await db.execute(query)
    user = result.scalars().first()

    if not user or not verify_password(form_date.password, user.hashed_password):
        raise HTTPException(status_code=404, detail= "can not find user")
    
    email = {"sub": user.email}
    access_token = create_access_token(email)

    return {"access_token": access_token,"token_type": "bearer"}




oauth_achema = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(db: AsyncSession = Depends(get_db), token: str = Depends(oauth_achema)):
    
    credential_exeception = HTTPException(
          status_code=status.HTTP_401_UNAUTHORIZED,
          detail= "could not validate credential",
          headers={"WWW-Authenticate" : "Bearer"}
     )
    
    try:
       payload =  jwt.decode(token, setting.SECRET_KEY, algorithms=[setting.ALGORITHM])
       email = payload.get("sub")
       if email == None:
           raise credential_exeception
    except JWTError:
        raise credential_exeception
    
    query = select(User).where(User.email == email)
    result = await db.execute(query)

    if result == None:
        raise credential_exeception
    
    return result



    
