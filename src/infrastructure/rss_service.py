import time
from datetime import datetime
from typing import List
import feedparser

from src.application.interfaces import RSSParserService
from src.domain.entities import Article


class FeedParserAdapter(RSSParserService):
    """Implementação concreta do leitor de RSS utilizando a biblioteca feedparser."""

    def fetch_articles(self, feed_url: str) -> List[Article]:
        feed = feedparser.parse(feed_url)
        articles = []

        for entry in feed.entries:
            # Converter a data de publicação do feedparser (time struct) para datetime
            published_at = datetime.utcnow()
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published_at = datetime.fromtimestamp(time.mktime(entry.published_parsed))

            # Extrair o conteúdo com fallback seguro para o resumo
            content = ""
            if hasattr(entry, "content") and entry.content:
                content = entry.content[0].get("value", "")
            elif hasattr(entry, "summary"):
                content = entry.summary

            article = Article(
                id=None,
                title=getattr(entry, "title", "Sem Título"),
                url=getattr(entry, "link", ""),
                summary=getattr(entry, "summary", ""),
                content=content,
                published_at=published_at,
                source=feed.feed.get("title", feed_url),
                clickbait_score=0.0,
                is_filtered=False,
            )
            articles.append(article)

        return articles