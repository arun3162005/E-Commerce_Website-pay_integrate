import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database import get_db
from models import User

load_dotenv(Path(__file__).with_name('.env'))
SECRET = os.getenv('JWT_SECRET_KEY', 'dev-only-change-me')
ALGORITHM = 'HS256'; pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto'); oauth2 = OAuth2PasswordBearer(tokenUrl='/api/auth/login')
def hash_password(password): return pwd_context.hash(password)
def verify_password(plain, hashed): return pwd_context.verify(plain, hashed)
def create_token(user_id): return jwt.encode({'sub': str(user_id), 'exp': datetime.now(timezone.utc) + timedelta(days=7)}, SECRET, algorithm=ALGORITHM)
def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expired token')
    try: user_id = int(jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get('sub'))
    except (JWTError, TypeError, ValueError): raise error
    user = db.get(User, user_id)
    if not user: raise error
    return user

