from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Optional, List

from src.infrastructure.database import get_db
from src.infrastructure.rss_service import FeedParserAdapter
from src.infrastructure.repositories import ArticleRepository
from src.application.use_cases import FetchAndProcessFeedUseCase

router = APIRouter(prefix="/news", tags=["News"])

class FeedRequest(BaseModel):
    feed_url: HttpUrl

class ArticleResponse(BaseModel):
    id: int
    title: str
    url: str
    summary: str | None = None
    content: str | None = None
    published_at: datetime | None = None
    source: str | None = None
    topic_id: int | None = None

    class Config:
        from_attributes = True

@router.post("/fetch")
def fetch_news(request: FeedRequest, db: Session = Depends(get_db)):
    try:
        rss_parser = FeedParserAdapter()
        article_repository = ArticleRepository(db)
        
        use_case = FetchAndProcessFeedUseCase(
            article_repository=article_repository,
            rss_parser=rss_parser
        )
        
        processed_count = use_case.execute(str(request.feed_url))
        
        return {
            "message": "Feed processado com sucesso!",
            "articles_processed": processed_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar o feed RSS: {str(e)}")

@router.get("/", response_model=List[ArticleResponse])
def list_articles(
    topic_id: Optional[int] = Query(None, description="Filtra as notícias por categoria (1 a 4)"),
    skip: int = 0, 
    limit: int = 30, 
    db: Session = Depends(get_db)
):
    """Endpoint GET para listar artigos, suporta filtragem por tópico."""
    article_repo = ArticleRepository(db)
    articles = article_repo.get_all(skip=skip, limit=limit, topic_id=topic_id)
    return articles