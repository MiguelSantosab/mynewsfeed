import time
from datetime import datetime
from typing import List
import feedparser
import requests
from bs4 import BeautifulSoup

from src.application.interfaces import RSSParserService
from src.domain.entities import Article


class FeedParserAdapter(RSSParserService):
    """Implementação concreta do leitor de RSS com scraping de suporte para conteúdo completo."""

    def _scrape_full_content(self, url: str) -> str:
        """Função auxiliar para ir buscar o texto completo da notícia à página web original."""
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code != 200:
                return ""

            soup = BeautifulSoup(response.text, "html.parser")
            
            # Procura por parágrafos dentro de tags comuns de corpo de notícias (ex: article, div de texto)
            # Ajusta os seletores se necessário conforme a estrutura dos sites que mais lês
            paragraphs = soup.find_all("p")
            
            # Junta os parágrafos num único texto formatado com quebras de linha
            full_text = "\n\n".join([p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 40])
            return full_text
        except Exception:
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

            # Tenta obter o conteúdo completo do RSS, se falhar ou for muito curto, faz scraping da página
            content = ""
            if hasattr(entry, "content") and entry.content:
                content = entry.content[0].get("value", "")
            
            # Se o conteúdo do RSS for fraco/vazio, recorremos ao scraping do link original
            if len(content) < 200 and url:
                scraped_text = self.scrape_full_content(url) if hasattr(self, 'scrape_full_content') else self._scrape_full_content(url)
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