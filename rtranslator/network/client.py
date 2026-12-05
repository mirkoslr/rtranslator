"""Handle remote translation requests over the Reticulum network."""
import threading
import RNS

from rtranslator.core.models import (
    TranslationRequest,
    TranslationResponse,
    TranslationError,
)
from rtranslator.network.protocol import (
    encode_request,
    decode_response,
)


APP_NAME = "rtranslator"
ASPECT = "translation"
REQUEST_PATH = "/translate"


class RemoteTranslationError(Exception):
    """Base exception for errors returned by a remote server."""

    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


class RemoteInvalidRequest(RemoteTranslationError):
    pass


class RemoteEmptyText(RemoteTranslationError):
    pass


class RemoteSourceLanguageNotAvailable(RemoteTranslationError):
    pass


class RemoteTargetLanguageNotAvailable(RemoteTranslationError):
    pass


class RemoteTranslationNotAvailable(RemoteTranslationError):
    pass


class RemoteTranslationFailed(RemoteTranslationError):
    pass


class RemoteInternalError(RemoteTranslationError):
    pass


REMOTE_ERROR_TYPES = {
    "INVALID_REQUEST": RemoteInvalidRequest,
    "EMPTY_TEXT": RemoteEmptyText,
    "SOURCE_LANGUAGE_NOT_AVAILABLE": RemoteSourceLanguageNotAvailable,
    "TARGET_LANGUAGE_NOT_AVAILABLE": RemoteTargetLanguageNotAvailable,
    "TRANSLATION_NOT_AVAILABLE": RemoteTranslationNotAvailable,
    "TRANSLATION_FAILED": RemoteTranslationFailed,
    "INTERNAL_ERROR": RemoteInternalError,
}


class TranslationClient:

    def __init__(self, identity):
        self.identity = identity

    def translate(
        self,
        destination_hash: str,
        request: TranslationRequest,
        timeout: float = 60.0,
    ) -> TranslationResponse:

        # Convert destination hash to bytes
        try:
            destination_hash = bytes.fromhex(
                destination_hash.strip()
            )
        except ValueError:
            raise ValueError("Invalid destination hash")

        expected_length = (
            RNS.Identity.TRUNCATED_HASHLENGTH // 8
        )

        if len(destination_hash) != expected_length:
            raise ValueError("Invalid destination hash length")

        # Request path if not already known
        if not RNS.Transport.has_path(destination_hash):
            if not RNS.Transport.await_path(
                destination_hash,
                timeout,
            ):
                raise TimeoutError("Server destination not found")

        # Recall server identity
        server_identity = RNS.Identity.recall(destination_hash)

        if server_identity is None:
            raise ConnectionError("Server identity not found")

        # Create outgoing destination
        server_destination = RNS.Destination(
            server_identity,
            RNS.Destination.OUT,
            RNS.Destination.SINGLE,
            APP_NAME,
            ASPECT,
        )

        # Link establishment
        link_ready = threading.Event()
        request_done = threading.Event()

        link_state = {}
        response_state = {}

        def link_established(link):
            link_ready.set()

        def link_closed(link):
            if not link_ready.is_set():
                link_state["error"] = ConnectionError(
                    "Link closed before establishment"
                )
                link_ready.set()

            if not request_done.is_set():
                response_state["error"] = ConnectionError(
                    "Link closed before response"
                )
                request_done.set()

        link = RNS.Link(
            server_destination,
            established_callback=link_established,
            closed_callback=link_closed,
        )

        try:
            if not link_ready.wait(timeout):
                raise TimeoutError(
                    "Link establishment timed out"
                )

            if "error" in link_state:
                raise link_state["error"]

            # Identify local client to the server
            link.identify(self.identity)

            # Response callback
            def response_received(receipt):
                try:
                    response_state["payload"] = (
                        receipt.get_response()
                    )
                except Exception as error:
                    response_state["error"] = error
                finally:
                    request_done.set()

            # Request failure callback
            def request_failed(receipt):
                response_state["error"] = ConnectionError(
                    "Translation request failed"
                )
                request_done.set()

            # Send JSON request
            receipt = link.request(
                REQUEST_PATH,
                data=encode_request(request),
                response_callback=response_received,
                failed_callback=request_failed,
                timeout=timeout,
            )

            if receipt is False:
                raise ConnectionError(
                    "Could not send translation request"
                )

            if not request_done.wait(timeout):
                raise TimeoutError(
                    "Translation request timed out"
                )

            if "error" in response_state:
                raise response_state["error"]

            payload = response_state.get("payload")

            if payload is None:
                raise ConnectionError("Empty server response")

            # Decode JSON response
            response = decode_response(payload)

            # Handle structured server errors
            if isinstance(response, TranslationError):
                error_type = REMOTE_ERROR_TYPES.get(
                    response.code,
                    RemoteTranslationError,
                )

                raise error_type(
                    response.code,
                    response.message,
                )

            if not isinstance(response, TranslationResponse):
                raise TypeError("Invalid server response")

            return response

        finally:
            link.teardown()
