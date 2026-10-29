from abc import ABC, abstractmethod
from typing import List
from src.domain.entities import Article


class ArticleRepository(ABC):
    """Contrato para persistência de artigos."""

    @abstractmethod
    def save(self, article: Article) -> None:
        pass


class RSSParserService(ABC):
    """Contrato para leitura e parsing de feeds RSS."""

    @abstractmethod
    def fetch_articles(self, feed_url: str) -> List[Article]:
        pass