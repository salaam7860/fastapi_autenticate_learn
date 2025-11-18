from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm


from app.account.models import UserCreate, UserOut
from app.account.services import change_password, create_user_account, process_email_verification, process_password_reset, reset_password_with_token, user_authentication, verify_email_token
from app.db.config import SessionDep
from app.account.auth import create_tokens, revoke_refresh_token, verify_refresh_token
from app.account.dependencies import get_current_user, require_admin


router = APIRouter(prefix="/account", tags=["User Account"])




@router.post("/register", response_model=UserOut)
def register(session: SessionDep, user: UserCreate)-> UserOut:
    return create_user_account(session, user)

@router.post("/login")
def login(session: SessionDep, form_data: OAuth2PasswordRequestForm = Depends()):
    user  = user_authentication(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="INVALID")
    tokens  = create_tokens(session, user)
    respones = JSONResponse(content={"access_token": tokens["access_token"]})
    
    # IMPO
    respones.set_cookie("refresh_token", tokens["refresh_token"], httponly=True, secure=True, samesite="lax", max_age=60*60*24*7)
    
    return respones


@router.post("/refresh")
def refresh_tokens(session: SessionDep, request: Request):
    token = request.cookies.get("refresh_token")
    if not token: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing Refresh Token")
    user = verify_refresh_token(session, token)
    if not user: 
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")
    return create_tokens(session, user)

@router.get("/me", response_model=UserOut)
def me(user = Depends(get_current_user)):
    return user

@router.post("/verify-request")
def send_verification_email(user = Depends(get_current_user)):
    return process_email_verification(user)


@router.get("/verify")
def verify_email(session: SessionDep, token:str):
    return verify_email_token(session, token)

@router.post("/change-password")
def password_change(session: SessionDep, new_password: str,user = Depends(get_current_user)):
    return change_password(session, user, new_password)

@router.post("/forget-password")
def reset_password(session: SessionDep, email: str):
    return process_password_reset(session, email)
    

@router.post("/forget-password-reset")  
def forget_password_reset(session: SessionDep, token: str, new_password: str):
    return reset_password_with_token(session, token, new_password)


@router.get("/admin")
def admin(user = Depends(require_admin)):
    return {"message": f"Welcome Admin {user.name}"}

@router.post("/logout")
def logout(session: SessionDep, request: Request):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=400, detail="user not found")
    if token:
        revoke_refresh_token(session, token)
    response = JSONResponse(content={"detail": "Logged Out"})
    response.delete_cookie("refresh_token")
    return response


