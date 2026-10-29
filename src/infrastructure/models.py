from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from src.infrastructure.database import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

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