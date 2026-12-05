"""Define the data models used by rTranslator."""
from dataclasses import dataclass

@dataclass
class TranslationRequest:
    text: str
    source_language: str
    target_language: str

@dataclass
class TranslationResponse:
    original_text: str
    translated_text: str
    source_language: str
    target_language: str

@dataclass
class TranslationError:
    code: str
    message: str
