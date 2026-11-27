from typing import List
from .http_client import HttpClient
from .parsers import ParserFactory
from .cleaning.pipeline import TextCleaningPipeline
from .metadata import MetadataExtractor
from .dto import WorkCandidate, ScrapedWork, WorkStatus, WorkMetadata
from .exceptions import NoWorksFoundError, ScraperError


class LibRuScraperService:
    """
    Главный сервис-оркестратор для загрузки и обработки произведений с lib.ru.
    """
    
    def __init__(self):
        self.http_client = HttpClient()
        self.parser_factory = ParserFactory()
        self.cleaning_pipeline = TextCleaningPipeline()
        self.metadata_extractor = MetadataExtractor()
    
    def scrape_author(self, author_page_url: str, top_n: int = 5) -> List[ScrapedWork]:
        """
        Загружает страницу автора, находит топ-N произведений по размеру,
        скачивает и очищает их.
        """
        # 1. Загружаем страницу автора
        html, encoding = self.http_client.fetch(author_page_url)
        
        # 2. Выбираем парсер
        parser = self.parser_factory.get_parser(author_page_url, html)
        
        # 3. Извлекаем имя автора
        author_name = parser.extract_author_name(author_page_url, html)
        
        # 4. Парсим список произведений
        candidates = parser.parse(author_page_url, html)
        
        if not candidates:
            raise NoWorksFoundError(f"No works found on page: {author_page_url}")
        
        # 5. Фильтруем и сортируем по размеру
        valid_candidates = [c for c in candidates if c.size_bytes > 10000]
        valid_candidates.sort(key=lambda x: x.size_bytes, reverse=True)
        top_candidates = valid_candidates[:top_n]
        
        # 6. Скачиваем и обрабатываем каждое произведение
        scraped_works = []
        for candidate in top_candidates:
            work = self._process_work(candidate, author_name)
            scraped_works.append(work)
        
        return scraped_works
    
    def _process_work(self, candidate: WorkCandidate, author_name: str) -> ScrapedWork:
        """Обрабатывает одно произведение: загрузка, очистка, метаданные."""
        try:
            # Загружаем файл
            raw_text, encoding = self.http_client.fetch(candidate.url)
            
            # Извлекаем метаданные
            if candidate.url.endswith(('.htm', '.html')):
                metadata = self.metadata_extractor.extract_from_html(
                    raw_text, 
                    source_url=candidate.url
                )
            else:
                metadata = self.metadata_extractor.extract_from_text(
                    raw_text, 
                    source_url=candidate.url
                )
            
            # Fallback на имя автора со страницы
            if not metadata.author:
                metadata.author = author_name
            
            # Fallback на название из кандидата
            if not metadata.title:
                metadata.title = candidate.title
            
            # Очищаем текст
            cleaned_text = self.cleaning_pipeline.clean(raw_text)
            
            return ScrapedWork(
                metadata=metadata,
                raw_text=raw_text,
                cleaned_text=cleaned_text,
                status=WorkStatus.CLEANED,
                file_size_bytes=candidate.size_bytes
            )
        
        except Exception as e:
            # Если что-то пошло не так, возвращаем работу со статусом ERROR
            return ScrapedWork(
                metadata=WorkMetadata(
                    author=author_name,
                    title=candidate.title,
                    source_url=candidate.url
                ),
                raw_text="",
                status=WorkStatus.ERROR,
                file_size_bytes=candidate.size_bytes,
                error_message=str(e)
            )