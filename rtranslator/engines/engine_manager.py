"""Manage the registration and retrieval of translation engines."""

from rtranslator.engines.base import TranslationEngine

class EngineManager:

    def __init__(self):
        self._engines = {}

    def register_engine(self, name: str, engine: TranslationEngine):
        self._engines[name] = engine

    def get_engine(self, name: str) -> TranslationEngine:
        if name not in self._engines:
            raise ValueError(f"Engine '{name}' is not registered")

        return self._engines[name]

    def list_engines(self) -> list[str]:
        return list(self._engines.keys())
