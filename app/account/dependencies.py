from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from sqlmodel import select

from app.db.config import SessionDep
from app.account.auth import decode_token
from app.account.models import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="account/login")


def get_current_user(session: SessionDep, token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Credentials.")
    stmt = select(User).where(User.id == int(payload.get("sub")))
    user= session.exec(stmt).first()
    if not user: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User Not Found.")
    return user 


def require_admin(user: User = Depends(get_current_user)):
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin Access Required")
    return user
