import re
from typing import List
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from .base import BaseAuthorPageParser
from ..dto import WorkCandidate


class LibRuParser(BaseAuthorPageParser):
    """Парсер для классических страниц lib.ru (формат Мошкова)."""
    
    # Формат: `**огл**(852k) [  65]       `**1\. Рыцарь из ниоткуда**
    SIZE_PATTERN = re.compile(r'\((\d+)k\)')
    
    def can_parse(self, url: str, html: str) -> bool:
        return 'lib.ru/' in url and 'az.lib.ru' not in url
    
    def parse(self, url: str, html: str) -> List[WorkCandidate]:
        soup = BeautifulSoup(html, 'html.parser')
        candidates = []
        
        # В классическом lib.ru ссылки часто идут в <pre> или в таблицах
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            
            if not re.search(r'\.(txt|htm|html)$', href, re.IGNORECASE):
                continue
            
            if self._is_garbage(href):
                continue
            
            # Размер в lib.ru обычно в скобках рядом со ссылкой
            parent_text = a_tag.parent.get_text()
            size_bytes = self._extract_size(parent_text)
            
            title = a_tag.get_text(strip=True)
            if not title or len(title) < 2:
                continue
            
            full_url = urljoin(url, href)
            
            candidates.append(WorkCandidate(
                url=full_url,
                title=title,
                size_bytes=size_bytes,
                raw_size_text=parent_text[:100]
            ))
        
        return candidates
    
    def extract_author_name(self, url: str, html: str) -> str:
        # В lib.ru имя автора часто в URL: /RUFANT/BUSHKOW/
        parts = url.strip('/').split('/')
        if len(parts) >= 3:
            return parts[-2].replace('_', ' ').title()
        return "Неизвестный автор"
    
    def _is_garbage(self, href: str) -> bool:
        garbage = ['mailto:', 'lib.ru/', 'gif', 'jpg', 'png', 'fb2']
        return any(g in href.lower() for g in garbage)
    
    def _extract_size(self, text: str) -> int:
        match = self.SIZE_PATTERN.search(text)
        if match:
            return int(match.group(1)) * 1024
        return 0