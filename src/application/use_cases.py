from src.application.interfaces import ArticleRepository, RSSParserService


class FetchAndProcessFeedUseCase:
    """Caso de uso para buscar, filtrar ruído/clickbait e guardar artigos de um feed RSS."""

    def __init__(
        self,
        article_repository: ArticleRepository,
        rss_parser: RSSParserService,
    ):
        self.article_repository = article_repository
        self.rss_parser = rss_parser

    def execute(self, feed_url: str) -> int:
        articles = self.rss_parser.fetch_articles(feed_url)
        processed_count = 0

        for article in articles:
            # Lógica simples de exemplo para detetar clickbait no título
            title_lower = article.title.lower()
            clickbait_keywords = ["surpreendente", "nunca vais acreditar", "chocante", "urgente"]
            
            if any(word in title_lower for word in clickbait_keywords):
                article.clickbait_score = 0.85
                article.is_filtered = True  # Marcado como ruído/clickbait

            # Guarda o artigo (através da interface de repositório)
            self.article_repository.save(article)
            processed_count += 1

        return processed_count