from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.domain.entities import User
from src.infrastructure.database import get_db
from src.infrastructure.repositories import SQLUserRepository

SECRET_KEY = "chave_secreta_super_segura_para_o_mynewsfeed"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

router = APIRouter(prefix="/auth", tags=["Autenticação"])


class UserCreate(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    repo = SQLUserRepository(db)
    
    # Verifica se o username já existe
    if repo.get_by_username(user_data.username):
        raise HTTPException(status_code=400, detail="Este username já está a ser utilizado.")

    # Cria o utilizador (respeitando a minimização de dados: apenas username e password hash)
    new_user = User(id=None, username=user_data.username, password_hash=user_data.password)
    repo.save(new_user)
    
    return {"message": "Utilizador registado com sucesso!"}


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    repo = SQLUserRepository(db)
    user = repo.get_by_username(form_data.username)

    if not user or not SQLUserRepository.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username ou password incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Gerar token JWT seguro e sem estado
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": user.username, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return {"access_token": encoded_jwt, "token_type": "bearer"}