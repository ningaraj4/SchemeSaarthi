from __future__ import annotations

import datetime
from typing import Any, Optional

import jwt
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy.orm import Session

from . import models
from .database import bootstrap_database, get_db
from .settings import get_ai_provider_status, get_settings


settings = get_settings()
bootstrap_database()

app = FastAPI(title="YojanaTracker Intelligent Agent API")

allow_credentials = "*" not in settings.cors_origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserCreate(BaseModel):
    email: str
    password: str
    name: str


class UserLogin(BaseModel):
    email: str
    password: str


class GoogleLogin(BaseModel):
    credential: str


class Token(BaseModel):
    access_token: str
    token_type: str


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    caste: Optional[str] = None
    annual_income: Optional[int] = None
    education: Optional[str] = None
    occupation: Optional[str] = None
    is_disabled: Optional[bool] = None
    is_minority: Optional[bool] = None
    minority_community: Optional[str] = None
    course: Optional[str] = None
    institution: Optional[str] = None
    documents: Optional[list[str]] = None


class ChatRequest(BaseModel):
    message: str
    history: Optional[list[dict[str, Any]]] = None


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(plain_password: str, stored_password: str | None) -> bool:
    if not stored_password:
        return False
    if stored_password.startswith("$2"):
        return password_context.verify(plain_password, stored_password)
    return stored_password == plain_password


def create_access_token(user_id: int) -> str:
    expiry = datetime.datetime.utcnow() + datetime.timedelta(days=settings.access_token_expiry_days)
    return jwt.encode(
        {"sub": str(user_id), "exp": expiry},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def serialize_profile(user: models.User) -> dict[str, Any]:
    profile = user.profile
    if profile is None:
        return {"email": user.email}
    return {
        "name": profile.name,
        "email": user.email,
        "phone": profile.phone,
        "state": profile.state,
        "district": profile.district,
        "gender": profile.gender,
        "age": profile.age,
        "caste": profile.caste,
        "annual_income": profile.annual_income,
        "education": profile.education,
        "occupation": profile.occupation,
        "is_disabled": profile.is_disabled,
        "is_minority": profile.is_minority,
        "minority_community": profile.minority_community,
        "course": profile.course,
        "institution": profile.institution,
        "documents": profile.documents or [],
        "followed_schemes": profile.followed_schemes or [],
    }


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> models.User:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        user_id = int(payload.get("sub"))
    except (jwt.PyJWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid auth credentials")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@app.post("/auth/signup", response_model=Token)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(email=user.email, hashed_password=hash_password(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    profile = models.UserProfile(user_id=new_user.id, name=user.name, documents=[])
    db.add(profile)
    db.commit()

    return {"access_token": create_access_token(new_user.id), "token_type": "bearer"}


@app.post("/auth/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if db_user.hashed_password is None:
        raise HTTPException(status_code=401, detail="Use Google sign-in for this account.")
    if not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    if not db_user.hashed_password.startswith("$2"):
        db_user.hashed_password = hash_password(user.password)
        db.commit()

    return {"access_token": create_access_token(db_user.id), "token_type": "bearer"}


@app.post("/auth/google", response_model=Token)
def google_login(login_data: GoogleLogin, db: Session = Depends(get_db)):
    try:
        request = google_requests.Request()
        if settings.google_client_id:
            id_info = id_token.verify_oauth2_token(login_data.credential, request, settings.google_client_id)
        else:
            id_info = id_token.verify_oauth2_token(login_data.credential, request)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid Google token")

    email = id_info["email"]
    name = id_info.get("name", "Google User")
    db_user = db.query(models.User).filter(models.User.email == email).first()

    if not db_user:
        db_user = models.User(email=email, hashed_password=None)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        profile = models.UserProfile(user_id=db_user.id, name=name, documents=[])
        db.add(profile)
        db.commit()

    return {"access_token": create_access_token(db_user.id), "token_type": "bearer"}


@app.get("/profile")
def get_profile(user: models.User = Depends(get_current_user)):
    return serialize_profile(user)


@app.post("/profile")
def update_profile(
    profile_data: ProfileUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    profile = user.profile
    if profile is None:
        profile = models.UserProfile(user_id=user.id, documents=[])
        db.add(profile)

    update_data = profile_data.model_dump(exclude_unset=True)
    new_email = update_data.pop("email", None)
    if new_email and new_email != user.email:
        email_taken = db.query(models.User).filter(models.User.email == new_email, models.User.id != user.id).first()
        if email_taken:
            raise HTTPException(status_code=400, detail="Email already registered")
        user.email = new_email

    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    db.refresh(user)
    return serialize_profile(user)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/ai/status")
def ai_status():
    return get_ai_provider_status()


@app.post("/chat")
def chat(request: ChatRequest, user: models.User = Depends(get_current_user)):
    from .rag.agent import get_chat_response

    result = get_chat_response(
        user_message=request.message,
        chat_history=request.history,
        user_profile=serialize_profile(user),
    )
    return result


@app.post("/upload")
def upload_document(file: UploadFile = File(...), user: models.User = Depends(get_current_user)):
    from .rag.vision import process_document

    result = process_document(file)
    extracted_profile = result.get("extracted_profile") or {}
    suggested_updates = {key: value for key, value in extracted_profile.items() if value not in (None, "", [], {})}

    recognized_documents = result.get("recognized_documents") or []
    existing_documents = set(user.profile.documents or []) if user.profile else set()
    if recognized_documents:
        suggested_updates["documents"] = sorted(existing_documents.union(recognized_documents))

    return {
        "message": "Document processed. Review the extracted details before saving them to your profile.",
        "summary": result.get("summary"),
        "document_type": result.get("document_type"),
        "provider": result.get("provider"),
        "model": result.get("model"),
        "recognized_documents": recognized_documents,
        "extracted_profile": extracted_profile,
        "suggested_profile_updates": suggested_updates,
        "notes": result.get("notes") or [],
        "provider_errors": result.get("provider_errors") or [],
    }
