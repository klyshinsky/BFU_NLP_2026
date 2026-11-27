from .base import BaseAuthorPageParser
from .az_lib_parser import AzLibParser
from .lib_ru_parser import LibRuParser
from ..exceptions import ParsingError


class ParserFactory:
    """Фабрика для выбора подходящего парсера."""
    
    def __init__(self):
        self.parsers: list[BaseAuthorPageParser] = [
            AzLibParser(),
            LibRuParser(),
        ]
    
    def get_parser(self, url: str, html: str) -> BaseAuthorPageParser:
        for parser in self.parsers:
            if parser.can_parse(url, html):
                return parser
        
        raise ParsingError(f"No suitable parser found for URL: {url}")