from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class User:
    """Representa um utilizador do sistema (sem recolha de dados pessoais)."""
    id: Optional[int]
    username: str
    password_hash: str


@dataclass
class Topic:
    """Representa um tópico de interesse (ex: Inteligência Artificial, Cibersegurança)."""
    id: Optional[int]
    name: str
    keywords: List[str] = field(default_factory=list)


@dataclass
class Article:
    """Representa uma notícia recolhida, limpa e avaliada."""
    id: Optional[int]
    title: str
    url: str
    summary: str
    content: str
    published_at: datetime
    source: str
    topic_id: Optional[int] = None
    clickbait_score: float = 0.0
    is_filtered: bool = False