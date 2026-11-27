from typing import List
from .steps import BaseCleaningStep, RemoveHeadersFooters, RemoveDuplicateLines, NormalizeWhitespace


class TextCleaningPipeline:
    """Pipeline для последовательной очистки текста."""
    
    def __init__(self, steps: List[BaseCleaningStep] = None):
        self.steps = steps or [
            RemoveHeadersFooters(),
            RemoveDuplicateLines(),
            NormalizeWhitespace(),
        ]
    
    def clean(self, text: str) -> str:
        """Применяет все шаги очистки последовательно."""
        for step in self.steps:
            text = step.process(text)
        return text