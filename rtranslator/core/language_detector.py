"""Detect the source language of a text using langid."""

import langid

def detect_language(text: str) -> str:
    """Detect the language of the provided text."""

    if not text or not text.strip():
        raise ValueError("Cannot detect language from empty text")

    language, score = langid.classify(text)

    return language
