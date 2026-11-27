import re
from typing import Optional
from bs4 import BeautifulSoup
from .dto import WorkMetadata


class MetadataExtractor:
    """Извлекает метаданные произведения из текста или HTML."""
    
    PATTERNS = {
        'author': [
            r'(?:Автор|Автор\s*:\s*)(.+)',
            r'([А-ЯЁ][а-яё]+\s+[А-ЯЁ]\.?\s*[А-ЯЁ]\.)',  # Иванов И.И.
        ],
        'title': [
            r'(?:Название|Название\s*:\s*)(.+)',
        ],
        'year': [
            r'(?:Год|Год\s*:\s*)(\d{4})',
            r'\[(\d{4})\]',
        ],
    }
    
    def extract_from_text(self, raw_text: str, source_url: Optional[str] = None) -> WorkMetadata:
        """Извлекает метаданные из первых строк текста."""
        lines = raw_text.split('\n')[:30]
        header = '\n'.join(lines)
        
        metadata = WorkMetadata(source_url=source_url)
        
        # Извлекаем автора
        for pattern in self.PATTERNS['author']:
            match = re.search(pattern, header)
            if match:
                metadata.author = match.group(1).strip()
                break
        
        # Извлекаем название
        for pattern in self.PATTERNS['title']:
            match = re.search(pattern, header)
            if match:
                metadata.title = match.group(1).strip()
                break
        
        # Извлекаем год
        for pattern in self.PATTERNS['year']:
            match = re.search(pattern, header)
            if match:
                metadata.year = int(match.group(1))
                break
        
        # Fallback: если метаданных нет, используем URL
        if not metadata.title and source_url:
            metadata.title = self._extract_title_from_url(source_url)
        
        if not metadata.author and source_url:
            metadata.author = self._extract_author_from_url(source_url)
        
        return metadata
    
    def extract_from_html(self, html: str, source_url: Optional[str] = None) -> WorkMetadata:
        """Извлекает метаданные из HTML-файла."""
        soup = BeautifulSoup(html, 'html.parser')
        metadata = WorkMetadata(source_url=source_url)
        
        # Пытаемся извлечь из <title>
        title_tag = soup.find('title')
        if title_tag:
            metadata.title = title_tag.get_text(strip=True)
        
        # Пытаемся извлечь из <h1>
        h1 = soup.find('h1')
        if h1 and not metadata.title:
            metadata.title = h1.get_text(strip=True)
        
        # Fallback на URL
        if not metadata.title and source_url:
            metadata.title = self._extract_title_from_url(source_url)
        
        return metadata
    
    def _extract_title_from_url(self, url: str) -> str:
        """Извлекает название из URL (последний сегмент без расширения)."""
        import os
        filename = os.path.basename(url)
        name = os.path.splitext(filename)[0]
        # Убираем префиксы типа "text_1925_"
        name = re.sub(r'^text_\d{4}_', '', name)
        return name.replace('_', ' ').title()
    
    def _extract_author_from_url(self, url: str) -> str:
        """Извлекает имя автора из URL."""
        parts = url.split('/')
        # Ищем сегмент с именем автора (обычно предпоследний)
        for part in reversed(parts):
            if part and not part.endswith(('.txt', '.htm', '.html')):
                return part.replace('_', ' ').title()
        return "Неизвестный автор"