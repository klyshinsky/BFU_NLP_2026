from abc import ABC, abstractmethod
from typing import List
from ..dto import WorkCandidate


class BaseAuthorPageParser(ABC):
    """Абстрактный базовый класс для парсеров страниц авторов."""
    
    @abstractmethod
    def can_parse(self, url: str, html: str) -> bool:
        """Проверяет, может ли этот парсер обработать данную страницу."""
        pass
    
    @abstractmethod
    def parse(self, url: str, html: str) -> List[WorkCandidate]:
        """Извлекает список произведений-кандидатов."""
        pass
    
    @abstractmethod
    def extract_author_name(self, url: str, html: str) -> str:
        """Извлекает имя автора со страницы."""
        pass