from fastapi import HTTPException, status
from sqlmodel import Session, select
from app.account.models import User, UserCreate, UserOut
from app.account.auth import create_password_verification_token, get_user_by_email, hash_password, verify_password, create_email_verification_token, verify_token_and_get_user_id



# CREATE USER_ACCOUNT
def create_user_account(session: Session, user: UserCreate) -> UserOut:
    # fetch email 
    stmt = select(User).where(User.email == user.email)
    # check if there is duplicate email
    if session.exec(stmt).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User Already Exist.")
    # add new user
    new_user = User(
        email= user.email,
        name = user.name,
        hashed_password = hash_password(user.password),
        is_verified= False
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user

# USER AUTHENTICATION 
def user_authentication(session: Session, email:str, password: str):
  stmt = select(User).where(User.email == email)
  user = session.exec(stmt).first()
  if not user or not verify_password(password, user.hashed_password):
    return None
  return user

# VERIFICATION SENT 
def process_email_verification(user: User):
    token = create_email_verification_token(user.id)
    link  = f"http://localhost:8000/account/verify?token={token}"
    print(f"Verify your email: {link}")
    return {"msg": "Verification email sent"}


# EMAIL VERIFICATION 
def verify_email_token(session: Session, token: str):
   user_id = verify_token_and_get_user_id(token, "verify")
   if not user_id: 
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")
   stmt = select(User).where(User.id == user_id)
   user = session.exec(stmt).first()
   if not user: 
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
   if user.is_verified == True:
      raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already verified")
   else:
      
      user.is_verified = True
      session.add(user)
      session.commit()
   return {"message": "Email verified successfully"}


def change_password(session: Session, user: User, new_password: str):
   user.hashed_password = hash_password(new_password)
   session.add(user)
   session.commit()
   session.refresh(user)  
   return {"message": "Password has been changed."}


def process_password_reset(session: Session, email: str):
   user = get_user_by_email(session, email)
   if not user: 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not Found")
   token  = create_password_verification_token(user.id)
   link = f"http://localhost:8000/account/resst-password?token={token}"
   print(f"Reset your password: {link}")
   return {"message": "Password reset link sent."}

def reset_password_with_token(session: Session, token: str,  new_password: str):
   user_id = verify_token_and_get_user_id(token, "reset")
   if not user_id: 
      raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expire token")
   stmt = select(User).where(User.id == user_id)
   user =  session.exec(stmt).first()
   if not user:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
   change_password(session, user, new_password)
   return {"message": "Password has been changed."}

