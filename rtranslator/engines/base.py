"""Define the abstract base class for translation engines."""

from abc import ABC, abstractmethod

class TranslationEngine(ABC):
    @abstractmethod
    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> str:
        pass
