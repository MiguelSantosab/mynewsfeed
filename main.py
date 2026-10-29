from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from src.infrastructure.database import engine, Base

# IMPORTANTE: Importar os modelos explicitamente para o SQLAlchemy os registar
from src.infrastructure.models import UserModel, ArticleModel

from src.presentation.auth_routes import router as auth_router
from src.presentation.news_routes import router as news_router


# Cria as tabelas na base de dados SQLite
Base.metadata.create_all(bind=engine)

app = FastAPI(title="MyNewsFeed", version="0.1.0")

# Servir ficheiros estáticos da pasta static (na raiz do projeto)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Registar rotas
app.include_router(auth_router)
app.include_router(news_router)

@app.get("/")
def read_root():
    return {"message": "Bem-vindo ao MyNewsFeed API!"}