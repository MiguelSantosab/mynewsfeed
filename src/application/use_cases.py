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

        # Mapeamento expandido de palavras-chave
        self.topic_rules = {
            1: ["governo", "partido", "ministro", "parlamento", "eleições", "política", "montenegro"],
            2: ["futebol", "benfica", "porto", "sporting", "liga", "campeonato", "ronaldo", "seleção"],
            3: ["tecnologia", "inteligência artificial", "apple", "google", "software", "cibersegurança"],
            4: ["sociedade", "saúde", "educação", "hospital", "escola", "polícia", "greve"],
            5: ["economia", "inflação", "mercados", "bce", "juros", "empresas", "impostos"],
            6: ["cultura", "cinema", "música", "literatura", "teatro", "arte", "exposição"],
            7: ["internacional", "guerra", "eua", "biden", "trump", "ucrânia", "europa", "onu"]
        }

    def _categorize(self, text: str) -> int | None:
        text_lower = text.lower()
        for topic_id, keywords in self.topic_rules.items():
            if any(word in text_lower for word in keywords):
                return topic_id
        return None

    def execute(self, feed_url: str) -> int:
        articles = self.rss_parser.fetch_articles(feed_url)
        processed_count = 0

        for article in articles:
            title_lower = article.title.lower()
            clickbait_keywords = ["surpreendente", "nunca vais acreditar", "chocante", "urgente"]
            
            if any(word in title_lower for word in clickbait_keywords):
                article.clickbait_score = 0.85
                article.is_filtered = True

            text_to_analyze = f"{article.title} {article.summary}"
            article.topic_id = self._categorize(text_to_analyze)

            self.article_repository.save(article)
            processed_count += 1

        return processed_count