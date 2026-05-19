from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, JSON
from sqlalchemy.orm import relationship

from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)

    profile = relationship("UserProfile", back_populates="owner", uselist=False)

class UserProfile(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    phone = Column(String)
    state = Column(String, nullable=True)
    district = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    caste = Column(String, nullable=True)
    annual_income = Column(Integer, nullable=True)
    education = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    is_disabled = Column(Boolean, default=False)
    is_minority = Column(Boolean, default=False)
    minority_community = Column(String, nullable=True)
    course = Column(String, nullable=True)
    institution = Column(String, nullable=True)
    
    # Store followed scheme IDs as JSON list
    followed_schemes = Column(JSON, default=list)
    documents = Column(JSON, default=list)

    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="profile")
