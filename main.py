from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from apscheduler.schedulers.background import BackgroundScheduler

from src.infrastructure.database import engine, Base, SessionLocal
# IMPORTANTE: Importar os modelos explicitamente para o SQLAlchemy os registar
from src.infrastructure.models import UserModel, ArticleModel

from src.presentation.auth_routes import router as auth_router
from src.presentation.news_routes import router as news_router

from src.infrastructure.rss_service import FeedParserAdapter
from src.infrastructure.repositories import ArticleRepository
from src.application.use_cases import FetchAndProcessFeedUseCase

# Lista de feeds RSS focada em jornalismo independente/investigação em Portugal
FEEDS_TO_FETCH = [
    "https://fumaca.pt/feed/",
    "https://paginaum.pt/feed/",
    "https://setentaequatro.pt/rss.xml"
]

def fetch_periodic_news():
    """Função que corre em background para ir buscar as notícias."""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] A iniciar extração automática de notícias...")
    
    # Criamos uma sessão de base de dados manual porque não estamos dentro de um endpoint (não há Depends)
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
        db.close() # É crucial fechar a sessão para evitar memory leaks

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Inicia o agendador em background
    scheduler = BackgroundScheduler()
    
    # Configura a função para correr a cada 15 minutos
    scheduler.add_job(fetch_periodic_news, 'interval', minutes=15)
    scheduler.start()
    
    # Executa a função imediatamente ao arrancar o servidor 
    # para não teres de esperar 15 minutos pela primeira extração
    fetch_periodic_news()
    
    yield # O servidor FastAPI está a correr a partir deste ponto
    
    # Limpa e desliga o agendador quando parares o servidor (Ctrl+C)
    scheduler.shutdown()

# Cria as tabelas na base de dados SQLite
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MyNewsFeed", version="0.1.0", lifespan=lifespan)

# Servir ficheiros estáticos da pasta static (na raiz do projeto)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Registar rotas
app.include_router(auth_router)
app.include_router(news_router)

@app.get("/")
def read_root():
    return {"message": "Bem-vindo ao MyNewsFeed API!"}