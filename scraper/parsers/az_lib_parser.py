import re
from typing import List
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .base import BaseAuthorPageParser
from ..dto import WorkCandidate


class AzLibParser(BaseAuthorPageParser):
    """Парсер для страниц az.lib.ru (более структурированный формат)."""
    
    SIZE_PATTERN = re.compile(r'[\(\s\*]*(\d+(?:\.\d+)?)\s*([kKmM])[\)\s\*]*')
    YEAR_PATTERN = re.compile(r'\[(\d{4})\]')
    
    def can_parse(self, url: str, html: str) -> bool:
        return 'az.lib.ru' in url
    
    def parse(self, url: str, html: str) -> List[WorkCandidate]:
        soup = BeautifulSoup(html, 'html.parser')
        candidates = []
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            
            # Фильтр расширений
            if not re.search(r'\.(txt|htm|html|shtml)$', href, re.IGNORECASE):
                continue
            
            # Фильтр мусора
            if self._is_garbage(href, a_tag.get_text()):
                continue
            
            # Извлечение размера из родительского блока
            parent_text = a_tag.parent.get_text(separator=' ', strip=True)
            size_bytes = self._extract_size(parent_text)
            
            title = self._clean_title(a_tag.get_text(strip=True))
            full_url = urljoin(url, href)
            
            candidates.append(WorkCandidate(
                url=full_url,
                title=title,
                size_bytes=size_bytes,
                raw_size_text=parent_text[:100]
            ))
        
        return candidates
    
    def extract_author_name(self, url: str, html: str) -> str:
        soup = BeautifulSoup(html, 'html.parser')
        # Ищем заголовок страницы или блок "Об авторе"
        h1 = soup.find('h1') or soup.find('title')
        if h1:
            return h1.get_text(strip=True).split(':')[0].strip()
        return "Неизвестный автор"
    
    def _is_garbage(self, href: str, text: str) -> bool:
        garbage_markers = [
            'mailto:', 'lib.ru/', 'gif', 'jpg', 'png', 
            'огл', 'скачать', 'fb2', 'назад', 'home'
        ]
        text_lower = (href + ' ' + text).lower()
        return any(marker in text_lower for marker in garbage_markers)
    
    def _extract_size(self, text: str) -> int:
        match = self.SIZE_PATTERN.search(text)
        if not match:
            return 0
        value = float(match.group(1))
        unit = match.group(2).lower()
        return int(value * 1024) if unit == 'k' else int(value * 1048576)
    
    def _clean_title(self, title: str) -> str:
        # Убираем нумерацию типа "1. ", "2. "
        return re.sub(r'^\d+\.\s*', '', title).strip()