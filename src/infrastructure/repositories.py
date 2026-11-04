from typing import Optional, List
import bcrypt
from sqlalchemy.orm import Session
from src.domain.entities import User, Article
from src.infrastructure.models import UserModel, ArticleModel


class SQLUserRepository:
    def __init__(self, db_session: Session):
        self.db = db_session

    def get_by_username(self, username: str) -> Optional[User]:
        model = self.db.query(UserModel).filter(UserModel.username == username).first()
        if not model:
            return None
        
        return User(id=model.id, username=model.username, password_hash=model.hashed_password)

    def save(self, user: User) -> User:
        # Encriptação direta com bcrypt: requer conversão de string para bytes (encode) e vice-versa (decode)
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(user.password_hash.encode('utf-8'), salt)
        hashed_str = hashed_bytes.decode('utf-8')
        
        db_user = UserModel(username=user.username, hashed_password=hashed_str)
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        user.id = db_user.id
        user.password_hash = db_user.hashed_password 
        return user

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        # O bcrypt.checkpw compara diretamente os bytes
        return bcrypt.checkpw(
            plain_password.encode('utf-8'), 
            hashed_password.encode('utf-8')
        )


class SQLArticleRepository:
    """Implementação do repositório de artigos utilizando SQLAlchemy."""

    def __init__(self, db_session: Session):
        self.db = db_session

    def save(self, article: Article) -> None:
        # Verificar se o artigo já existe pelo URL para evitar duplicados
        existing = self.db.query(ArticleModel).filter(ArticleModel.url == article.url).first()
        if existing:
            return

        db_article = ArticleModel(
            title=article.title,
            url=article.url,
            summary=article.summary,
            content=article.content,
            published_at=article.published_at,
            source=article.source,
            topic_id=article.topic_id,
            clickbait_score=article.clickbait_score,
            is_filtered=article.is_filtered,
        )
        self.db.add(db_article)
        self.db.commit()

    def get_all(self, skip: int = 0, limit: int = 30, topic_id: Optional[int] = None) -> List[ArticleModel]:
        """Retorna artigos paginados. Se topic_id for passado, filtra os resultados."""
        query = self.db.query(ArticleModel)
        
        if topic_id is not None:
            query = query.filter(ArticleModel.topic_id == topic_id)
            
        # Ordena pela data de publicação (mais recentes primeiro)
        return query.order_by(ArticleModel.published_at.desc()).offset(skip).limit(limit).all()

# Alias para garantir compatibilidade com as importações nas rotas
ArticleRepository = SQLArticleRepository