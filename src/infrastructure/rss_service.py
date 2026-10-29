import time
from datetime import datetime
from typing import List
import feedparser
import trafilatura

from src.application.interfaces import RSSParserService
from src.domain.entities import Article


class FeedParserAdapter(RSSParserService):
    """Implementação concreta do leitor de RSS com scraping inteligente via Trafilatura."""

    def _scrape_full_content(self, url: str) -> str:
        """Extrai o texto completo de qualquer site de forma inteligente e limpa."""
        try:
            downloaded = trafilatura.fetch_url(url)
            if downloaded:
                # Extrai apenas o corpo principal do artigo
                text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
                return text if text else ""
            return ""
        except Exception as e:
            print(f"Erro no scraping: {e}")
            return ""

    def fetch_articles(self, feed_url: str) -> List[Article]:
        feed = feedparser.parse(feed_url)
        articles = []

        for entry in feed.entries:
            published_at = datetime.utcnow()
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published_at = datetime.fromtimestamp(time.mktime(entry.published_parsed))

            summary = getattr(entry, "summary", "")
            url = getattr(entry, "link", "")

            # Tenta obter o conteúdo completo do RSS
            content = ""
            if hasattr(entry, "content") and entry.content:
                content = entry.content[0].get("value", "")
            
            # Se o conteúdo do RSS for fraco/vazio, recorre ao scraping genérico com Trafilatura
            if len(content) < 200 and url:
                scraped_text = self._scrape_full_content(url)
                content = scraped_text if scraped_text else summary

            if not content:
                content = summary

            article = Article(
                id=None,
                title=getattr(entry, "title", "Sem Título"),
                url=url,
                summary=summary,
                content=content,
                published_at=published_at,
                source=feed.feed.get("title", feed_url),
                clickbait_score=0.0,
                is_filtered=False,
            )
            articles.append(article)

        return articles