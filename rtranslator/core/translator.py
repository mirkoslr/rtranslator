"""Coordinate text translation using the configured translation engine."""

from rtranslator.core.models import TranslationRequest, TranslationResponse
from rtranslator.engines.engine_manager import EngineManager
from rtranslator.core.language_detector import detect_language

class TranslationService:

    def __init__(
        self,
        engine_manager: EngineManager,
        engine_name: str = "argos",
    ):
        self.engine_manager = engine_manager
        self.engine_name = engine_name

    def translate(self, request: TranslationRequest) -> TranslationResponse:
        engine = self.engine_manager.get_engine(self.engine_name)

        source_language = request.source_language

        if source_language == "auto":
            source_language = detect_language(request.text)

        translated_text = engine.translate(
            request.text,
            source_language,
            request.target_language,
        )

        return TranslationResponse(
            original_text=request.text,
            translated_text=translated_text,
            source_language=source_language,
            target_language=request.target_language,
        )
