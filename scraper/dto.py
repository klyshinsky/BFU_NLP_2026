from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from enum import Enum


class SourceType(str, Enum):
    LIB_RU = "lib_ru"
    USER_UPLOAD = "user_upload"


class WorkStatus(str, Enum):
    PENDING = "pending"
    CLEANED = "cleaned"
    ERROR = "error"


@dataclass
class WorkCandidate:
    """Сырой кандидат в произведения, найденный на странице автора."""
    url: str
    title: str
    size_bytes: int = 0
    raw_size_text: Optional[str] = None  # для отладки (например, "852k")


@dataclass
class WorkMetadata:
    """Метаданные произведения, извлеченные из файла или страницы."""
    author: Optional[str] = None
    title: Optional[str] = None
    year: Optional[int] = None
    source_url: Optional[str] = None
    genres: list[str] = field(default_factory=list)


@dataclass
class ScrapedWork:
    """Полный результат обработки одного произведения."""
    metadata: WorkMetadata
    raw_text: str
    cleaned_text: Optional[str] = None
    status: WorkStatus = WorkStatus.PENDING
    file_size_bytes: int = 0
    error_message: Optional[str] = None
    scraped_at: datetime = field(default_factory=datetime.utcnow)