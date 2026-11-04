from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from apscheduler.schedulers.background import BackgroundScheduler

from src.infrastructure.database import engine, Base, SessionLocal
from src.infrastructure.models import UserModel, ArticleModel, UserPreferenceModel

from src.presentation.auth_routes import router as auth_router
from src.presentation.news_routes import router as news_router

from src.infrastructure.rss_service import FeedParserAdapter
from src.infrastructure.repositories import ArticleRepository
from src.application.use_cases import FetchAndProcessFeedUseCase

from fastapi.responses import RedirectResponse

# Fontes expandidas
FEEDS_TO_FETCH = [
    "https://fumaca.pt/feed/",
    "https://paginaum.pt/feed/",
    "https://www.rtp.pt/noticias/rss",
    "https://feed.tsf.pt/noticias/rss",
    "https://eco.sapo.pt/feed/",
    "https://observador.pt/feed/"
]

def fetch_periodic_news():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] A iniciar extração automática de notícias...")
    db = SessionLocal()
    try:
        article_repo = ArticleRepository(db)
        rss_parser = FeedParserAdapter()
        use_case = FetchAndProcessFeedUseCase(
            article_repository=article_repo,
            rss_parser=rss_parser
        )
        
        for feed in FEEDS_TO_FETCH:
            try:
                processed = use_case.execute(feed)
                print(f" - {feed}: {processed} artigos guardados/atualizados.")
            except Exception as e:
                print(f" - Erro no feed {feed}: {str(e)}")
    finally:
        db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler = BackgroundScheduler()
    scheduler.add_job(fetch_periodic_news, 'interval', minutes=15)
    scheduler.start()
    fetch_periodic_news()
    yield
    scheduler.shutdown()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="MyNewsFeed", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth_router)
app.include_router(news_router)

@app.get("/")
def read_root():
    return RedirectResponse(url="/static/index.html")