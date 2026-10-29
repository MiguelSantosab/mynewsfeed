from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from datetime import datetime

from src.infrastructure.database import get_db
from src.infrastructure.rss_service import FeedParserAdapter
from src.infrastructure.repositories import ArticleRepository
from src.application.use_cases import FetchAndProcessFeedUseCase

router = APIRouter(prefix="/news", tags=["News"])

# Esquema Pydantic para o pedido de fetch
class FeedRequest(BaseModel):
    feed_url: HttpUrl

# Esquema Pydantic para a resposta de cada artigo na listagem
class ArticleResponse(BaseModel):
    id: int
    title: str
    url: str
    summary: str | None = None
    ontent: str | None = None
    published_at: datetime | None = None
    source: str | None = None

    class Config:
        from_attributes = True

@router.post("/fetch")
def fetch_news(request: FeedRequest, db: Session = Depends(get_db)):
    try:
        rss_parser = FeedParserAdapter()
        article_repository = ArticleRepository(db)
        
        # Passa os argumentos com os nomes exatos que o caso de uso espera
        use_case = FetchAndProcessFeedUseCase(
            article_repository=article_repository,
            rss_parser=rss_parser
        )
        
        # Converte o HttpUrl do Pydantic para string antes de passar ao use case
        processed_count = use_case.execute(str(request.feed_url))
        
        return {
            "message": "Feed processado com sucesso!",
            "articles_processed": processed_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar o feed RSS: {str(e)}")

@router.get("/", response_model=list[ArticleResponse])
def list_articles(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    """Endpoint GET para listar os artigos guardados na base de dados com paginação."""
    article_repo = ArticleRepository(db)
    articles = article_repo.get_all(skip=skip, limit=limit)
    return articles