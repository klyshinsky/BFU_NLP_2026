import re
import chardet
from typing import Optional
from .exceptions import EncodingDetectionError


class EncodingDetector:
    """
    Многоуровневый детектор кодировки с приоритетом cp1251 для lib.ru.
    """
    
    CYRILLIC_PATTERN = re.compile(r'[а-яА-ЯёЁ]{3,}')
    
    def detect(self, raw_bytes: bytes, http_charset: Optional[str] = None) -> str:
        """
        Определяет кодировку по следующему приоритету:
        1. HTTP-заголовок Content-Type
        2. <meta charset="..."> в HTML
        3. Принудительная проверка cp1251
        4. chardet
        5. utf-8 fallback
        """
        # 1. Из HTTP-заголовка
        if http_charset:
            return self._normalize(http_charset)
        
        # 2. Из meta-тега
        meta_charset = self._extract_from_meta(raw_bytes)
        if meta_charset:
            return self._normalize(meta_charset)
        
        # 3. Попытка cp1251 (приоритет для lib.ru)
        if self._is_valid_cp1251(raw_bytes):
            return 'cp1251'
        
        # 4. chardet
        detected = chardet.detect(raw_bytes[:10000])
        if detected['confidence'] and detected['confidence'] > 0.8:
            return self._normalize(detected['encoding'])
        
        # 5. Fallback
        return 'utf-8'
    
    def _extract_from_meta(self, raw_bytes: bytes) -> Optional[str]:
        """Ищет charset в meta-тегах (работает с сырыми байтами)."""
        patterns = [
            rb'<meta[^>]+charset=["\']?([^"\'\s;>]+)',
            rb'<meta[^>]+content=["\'][^"\']*charset=([^"\'\s;]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, raw_bytes[:2048], re.IGNORECASE)
            if match:
                return match.group(1).decode('ascii', errors='ignore')
        return None
    
    def _is_valid_cp1251(self, raw_bytes: bytes) -> bool:
        """Проверяет, декодируется ли текст как cp1251 с кириллицей."""
        try:
            sample = raw_bytes[:2048].decode('cp1251')
            return bool(self.CYRILLIC_PATTERN.search(sample))
        except UnicodeDecodeError:
            return False
    
    def _normalize(self, charset: str) -> str:
        """Нормализует названия кодировок (windows-1251 → cp1251)."""
        charset = charset.lower().strip()
        aliases = {
            'windows-1251': 'cp1251',
            'win-1251': 'cp1251',
            'win1251': 'cp1251',
            'ansi': 'cp1251',
        }
        return aliases.get(charset, charset)