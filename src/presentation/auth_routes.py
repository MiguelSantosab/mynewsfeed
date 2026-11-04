from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from pydantic import BaseModel
from sqlalchemy.orm import Session

from src.domain.entities import User
from src.infrastructure.database import get_db
from src.infrastructure.repositories import SQLUserRepository
from src.infrastructure.models import UserModel, UserPreferenceModel

SECRET_KEY = "chave_secreta_super_segura_para_o_mynewsfeed"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

router = APIRouter(prefix="/auth", tags=["Autenticação"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserPreferencesUpdate(BaseModel):
    topic_ids: List[int]

# Função auxiliar para extrair e validar o utilizador logado através do Token JWT
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(UserModel).filter(UserModel.username == username).first()
    if user is None:
        raise credentials_exception
    return user

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    repo = SQLUserRepository(db)
    if repo.get_by_username(user_data.username):
        raise HTTPException(status_code=400, detail="Este username já está a ser utilizado.")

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

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": user.username, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return {"access_token": encoded_jwt, "token_type": "bearer"}

@router.post("/preferences", status_code=status.HTTP_200_OK)
def update_preferences(
    prefs: UserPreferencesUpdate, 
    current_user: UserModel = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Guarda os tópicos favoritos do utilizador logado."""
    # Apaga as preferências antigas para evitar duplicados ou dados órfãos
    db.query(UserPreferenceModel).filter(UserPreferenceModel.user_id == current_user.id).delete()
    
    # Insere as novas preferências
    for topic_id in prefs.topic_ids:
        new_pref = UserPreferenceModel(user_id=current_user.id, topic_id=topic_id)
        db.add(new_pref)
        
    db.commit()
    return {"message": "Preferências atualizadas com sucesso!"}

@router.get("/preferences", response_model=UserPreferencesUpdate)
def get_preferences(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    """Devolve a lista de topic_ids que o utilizador logado segue."""
    prefs = db.query(UserPreferenceModel).filter(UserPreferenceModel.user_id == current_user.id).all()
    topic_ids = [p.topic_id for p in prefs]
    return {"topic_ids": topic_ids}