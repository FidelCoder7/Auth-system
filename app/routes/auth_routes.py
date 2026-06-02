from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, TokenBlacklist
from app.schemas import UserRegister, UserLogin, TokenResponse, MessageResponse, TokenRefreshRequest, UserResponse
from app.auth.password import hash_password, verify_password
from app.auth.jwt_handler import create_access_token, create_refresh_token, decode_token
from app.auth.oauth import oauth
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

# ── REGISTER ─────────────────────────────────────────────────
@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    # Check if email already exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check if username already exists
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

# ── LOGIN ─────────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is disabled")

    token_data = {"sub": str(user.id), "email": user.email}
    
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )

# ── REFRESH TOKEN ─────────────────────────────────────────────
@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: TokenRefreshRequest, db: Session = Depends(get_db)):
    payload = decode_token(body.refresh_token)
    
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    
    # Check if token is blacklisted (logged out)
    blacklisted = db.query(TokenBlacklist).filter(
        TokenBlacklist.token == body.refresh_token
    ).first()
    if blacklisted:
        raise HTTPException(status_code=401, detail="Token has been revoked")
    
    token_data = {"sub": payload["sub"], "email": payload["email"]}
    
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )

# ── LOGOUT ────────────────────────────────────────────────────
@router.post("/logout", response_model=MessageResponse)
def logout(body: TokenRefreshRequest, db: Session = Depends(get_db)):
    """Blacklist the refresh token so it can't be used again."""
    blacklist_entry = TokenBlacklist(token=body.refresh_token)
    db.add(blacklist_entry)
    db.commit()
    return MessageResponse(message="Successfully logged out")

# ── GOOGLE OAUTH: REDIRECT ────────────────────────────────────
@router.get("/google")
async def google_login(request: Request):
    """Redirect user to Google's OAuth consent screen."""
    redirect_uri = settings.GOOGLE_REDIRECT_URI
    return await oauth.google.authorize_redirect(request, redirect_uri)

# ── GOOGLE OAUTH: CALLBACK ────────────────────────────────────
@router.get("/google/callback", response_model=TokenResponse)
async def google_callback(request: Request, db: Session = Depends(get_db)):
    """Google redirects here after user consents."""
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception:
        raise HTTPException(status_code=400, detail="Google OAuth failed")
    
    user_info = token.get("userinfo")
    if not user_info:
        raise HTTPException(status_code=400, detail="Could not retrieve user info from Google")
    
    # Find or create user
    user = db.query(User).filter(User.email == user_info["email"]).first()
    if not user:
        user = User(
            email=user_info["email"],
            username=user_info.get("name", user_info["email"].split("@")[0]),
            oauth_provider="google",
            oauth_id=user_info["sub"],
            is_verified=True,  # Google accounts are pre-verified
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    token_data = {"sub": str(user.id), "email": user.email}
    
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
    )
