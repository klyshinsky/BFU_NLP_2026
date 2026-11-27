import requests
from typing import Tuple, Optional
from .encoding import EncodingDetector


class HttpClient:
    """Обертка над requests с автоматическим определением кодировки."""
    
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (LiteraryAnalysisBot/1.0)',
        'Accept': 'text/html,text/plain,*/*',
        'Accept-Language': 'ru,en;q=0.5',
    }
    
    def __init__(self, timeout: int = 30, retries: int = 3):
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)
        self.encoding_detector = EncodingDetector()
    
    def fetch(self, url: str) -> Tuple[str, str]:
        """
        Загружает URL и возвращает (decoded_text, encoding).
        Автоматически определяет кодировку.
        """
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        
        http_charset = response.encoding
        encoding = self.encoding_detector.detect(
            response.content, 
            http_charset=http_charset
        )
        
        text = response.content.decode(encoding, errors='replace')
        return text, encoding
    
    def fetch_bytes(self, url: str) -> Tuple[bytes, str]:
        """Загружает URL и возвращает (raw_bytes, encoding)."""
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        
        encoding = self.encoding_detector.detect(
            response.content, 
            http_charset=response.encoding
        )
        return response.content, encoding