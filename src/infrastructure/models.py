from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from src.infrastructure.database import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    # Corrigido de email para username para manter consistência com a entidade User
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    
    # Relação com as preferências de tópicos do utilizador
    preferences = relationship("UserPreferenceModel", back_populates="user", cascade="all, delete-orphan")


class UserPreferenceModel(Base):
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    topic_id = Column(Integer, nullable=False) # Ex: 1 (Política), 2 (Desporto), etc.
    
    user = relationship("UserModel", back_populates="preferences")


class ArticleModel(Base):
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    url = Column(String, unique=True, index=True, nullable=False)
    summary = Column(String, nullable=True)
    content = Column(String, nullable=True)
    published_at = Column(DateTime, nullable=True)
    source = Column(String, nullable=True)
    topic_id = Column(Integer, nullable=True)
    clickbait_score = Column(Float, nullable=True)
    is_filtered = Column(Boolean, default=False)