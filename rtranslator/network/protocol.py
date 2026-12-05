"""Encode and decode translation messages exchanged over the network."""

import json
from dataclasses import asdict
from typing import Union

from rtranslator.core.models import (
    TranslationRequest,
    TranslationResponse,
    TranslationError,
)

class ProtocolError(ValueError):
    """Raised when a network payload does not follow the protocol."""

def _decode_json(payload: bytes) -> dict:
    try:
        data = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ProtocolError("Invalid JSON payload") from error

    if not isinstance(data, dict):
        raise ProtocolError("Payload must be a JSON object")

    return data

def _validate_fields(data: dict, expected_fields: set):
    if set(data.keys()) != expected_fields:
        raise ProtocolError("Invalid payload fields")

    for field, value in data.items():
        if not isinstance(value, str):
            raise ProtocolError(
                f"Field '{field}' must be a string"
            )

def _encode_json(data: dict) -> bytes:
    return json.dumps(
        data,
        ensure_ascii=False,
    ).encode("utf-8")

def encode_request(request: TranslationRequest) -> bytes:
    return _encode_json(asdict(request))

def decode_request(payload: bytes) -> TranslationRequest:
    data = _decode_json(payload)

    expected_fields = {
        "text",
        "source_language",
        "target_language",
    }

    _validate_fields(data, expected_fields)

    if not data["source_language"].strip():
        raise ProtocolError("Source language cannot be empty")

    if not data["target_language"].strip():
        raise ProtocolError("Target language cannot be empty")

    return TranslationRequest(**data)

def encode_response(
    response: Union[TranslationResponse, TranslationError],
) -> bytes:

    if isinstance(response, TranslationError):
        return encode_error(response)

    if not isinstance(response, TranslationResponse):
        raise TypeError("Invalid response type")

    return _encode_json(asdict(response))

def encode_error(error: TranslationError) -> bytes:
    if not isinstance(error, TranslationError):
        raise TypeError("Invalid error type")

    if not error.code.strip():
        raise ValueError("Error code cannot be empty")

    if not error.message.strip():
        raise ValueError("Error message cannot be empty")

    return _encode_json({
        "error": {
            "code": error.code,
            "message": error.message,
        }
    })

def decode_response(
    payload: bytes,
) -> Union[TranslationResponse, TranslationError]:

    data = _decode_json(payload)

    # Check for an error response
    if "error" in data:
        if set(data.keys()) != {"error"}:
            raise ProtocolError("Invalid error response structure")

        error_data = data["error"]

        if not isinstance(error_data, dict):
            raise ProtocolError("Invalid error object")

        _validate_fields(
            error_data,
            {"code", "message"},
        )

        if not error_data["code"].strip():
            raise ProtocolError("Error code cannot be empty")

        if not error_data["message"].strip():
            raise ProtocolError("Error message cannot be empty")

        return TranslationError(**error_data)

    # Otherwise, check for a successful translation response
    expected_fields = {
        "original_text",
        "translated_text",
        "source_language",
        "target_language",
    }

    _validate_fields(data, expected_fields)

    return TranslationResponse(**data)
