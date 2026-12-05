"""Handle incoming translation requests over the Reticulum network."""

import RNS

from rtranslator.core.models import TranslationError
from rtranslator.engines.argos import (
    SourceLanguageNotAvailable,
    TargetLanguageNotAvailable,
    TranslationNotAvailable,
)
from rtranslator.network.protocol import (
    ProtocolError,
    decode_request,
    encode_response,
)


APP_NAME = "rtranslator"
ASPECT = "translation"
REQUEST_PATH = "/translate"


class TranslationServer:

    def __init__(
        self,
        identity,
        translation_service,
        allowed_clients=None,
        no_auth=False,
    ):
        self.translation_service = translation_service

        # Create the server destination
        self.destination = RNS.Destination(
            identity,
            RNS.Destination.IN,
            RNS.Destination.SINGLE,
            APP_NAME,
            ASPECT,
        )

        # Configure request authorization
        if no_auth:
            allow = RNS.Destination.ALLOW_ALL
            allowed_list = None
        else:
            allow = RNS.Destination.ALLOW_LIST
            allowed_list = allowed_clients or []

        # Register the translation request handler
        self.destination.register_request_handler(
            REQUEST_PATH,
            response_generator=self._handle_request,
            allow=allow,
            allowed_list=allowed_list,
        )

    def _error_response(self, code, message):
        return encode_response(
            TranslationError(
                code=code,
                message=message,
            )
        )

    def _handle_request(
        self,
        path,
        data,
        request_id,
        link_id,
        remote_identity,
        requested_at,
    ):
        # Decode and validate the incoming request
        try:
            request = decode_request(data)

        except ProtocolError as error:
            RNS.log(
                f"Invalid translation request: {error}"
            )

            return self._error_response(
                "INVALID_REQUEST",
                str(error),
            )

        except Exception as error:
            RNS.log(
                f"Unexpected request decoding error: {error}"
            )

            return self._error_response(
                "INTERNAL_ERROR",
                "Internal server error",
            )

        # Validate translation text
        if not request.text.strip():
            return self._error_response(
                "EMPTY_TEXT",
                "Translation text cannot be empty",
            )

        # Execute translation
        try:
            response = self.translation_service.translate(
                request
            )

        except SourceLanguageNotAvailable as error:
            return self._error_response(
                "SOURCE_LANGUAGE_NOT_AVAILABLE",
                str(error),
            )

        except TargetLanguageNotAvailable as error:
            return self._error_response(
                "TARGET_LANGUAGE_NOT_AVAILABLE",
                str(error),
            )

        except TranslationNotAvailable as error:
            return self._error_response(
                "TRANSLATION_NOT_AVAILABLE",
                str(error),
            )

        except Exception as error:
            RNS.log(
                f"Translation execution failed: {error}"
            )

            return self._error_response(
                "TRANSLATION_FAILED",
                "Translation could not be completed",
            )

        # Encode successful response
        try:
            return encode_response(response)

        except Exception as error:
            RNS.log(
                f"Response encoding failed: {error}"
            )

            return self._error_response(
                "INTERNAL_ERROR",
                "Internal server error",
            )

    def announce(self):
        self.destination.announce()
