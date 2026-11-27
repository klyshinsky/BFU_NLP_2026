class ScraperError(Exception):
    """Базовое исключение для всех ошибок скрапера."""
    pass


class EncodingDetectionError(ScraperError):
    """Не удалось определить кодировку."""
    pass


class ParsingError(ScraperError):
    """Ошибка парсинга страницы автора."""
    pass


class TextCleaningError(ScraperError):
    """Ошибка при очистке текста."""
    pass


class NoWorksFoundError(ParsingError):
    """На странице автора не найдено ни одного произведения."""
    pass