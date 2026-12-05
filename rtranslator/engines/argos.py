"""Implement the Argos Translate engine for text translation."""

import logging
import ctranslate2

ctranslate2.set_log_level(logging.ERROR)
logging.getLogger("stanza").disabled = True

import argostranslate.translate

from rtranslator.engines.base import TranslationEngine


class SourceLanguageNotAvailable(ValueError):
    """Raised when the source language is not installed."""


class TargetLanguageNotAvailable(ValueError):
    """Raised when the target language is not installed."""


class TranslationNotAvailable(ValueError):
    """Raised when no translation route exists."""


class ArgosEngine(TranslationEngine):

    def translate(
        self,
        text: str,
        source_language: str,
        target_language: str,
    ) -> str:

        # Check source language
        from_lang = argostranslate.translate.get_language_from_code(
            source_language
        )

        if from_lang is None:
            raise SourceLanguageNotAvailable(
                f"Source language '{source_language}' is not installed"
            )

        # Check target language
        to_lang = argostranslate.translate.get_language_from_code(
            target_language
        )

        if to_lang is None:
            raise TargetLanguageNotAvailable(
                f"Target language '{target_language}' is not installed"
            )

        # Check translation route
        translation = from_lang.get_translation(to_lang)

        if translation is None:
            raise TranslationNotAvailable(
                f"No translation route available from "
                f"{source_language} to {target_language}"
            )

        # Execute translation
        return translation.translate(text)
