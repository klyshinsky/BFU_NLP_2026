from abc import ABC, abstractmethod


class BaseCleaningStep(ABC):
    """Абстрактный шаг очистки текста."""
    
    @abstractmethod
    def process(self, text: str) -> str:
        """Применяет шаг очистки к тексту."""
        pass


class RemoveHeadersFooters(BaseCleaningStep):
    """Удаляет колонтитулы lib.ru в начале и конце файла."""
    
    MARKERS = [
        'lib.ru', 'мошков', 'скачать', 'оглавление', 
        'fb2', 'библиотека', '***', '---'
    ]
    
    def process(self, text: str) -> str:
        lines = text.split('\n')
        
        # Удаляем первые строки с мусором
        start_idx = 0
        for i, line in enumerate(lines[:20]):
            if any(marker in line.lower() for marker in self.MARKERS):
                start_idx = i + 1
            else:
                break
        
        # Удаляем последние строки с мусором
        end_idx = len(lines)
        for i in range(len(lines) - 1, max(len(lines) - 20, 0), -1):
            if any(marker in lines[i].lower() for marker in self.MARKERS):
                end_idx = i
            else:
                break
        
        return '\n'.join(lines[start_idx:end_idx])


class RemoveDuplicateLines(BaseCleaningStep):
    """Удаляет строки, которые повторяются более 3 раз."""
    
    def process(self, text: str) -> str:
        lines = text.split('\n')
        line_counts = {}
        
        # Подсчитываем вхождения
        for line in lines:
            normalized = line.strip()
            if normalized:
                line_counts[normalized] = line_counts.get(normalized, 0) + 1
        
        # Фильтруем дубликаты
        result = []
        seen = set()
        for line in lines:
            normalized = line.strip()
            if not normalized:
                result.append(line)
                continue
            
            if line_counts[normalized] > 3:
                if normalized not in seen:
                    result.append(line)
                    seen.add(normalized)
            else:
                result.append(line)
        
        return '\n'.join(result)


class NormalizeWhitespace(BaseCleaningStep):
    """Нормализует пробелы и пустые строки."""
    
    def process(self, text: str) -> str:
        import re
        # Заменяем множественные пробелы/табы на один пробел
        text = re.sub(r'[ \t]+', ' ', text)
        # Схлопываем более 2 пустых строк в одну
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()