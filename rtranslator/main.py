"""Provide the main entry point for the rTranslator CLI.

Initialize the application and dispatch command-line operations,
including translation, language package management, and server startup.
"""
import time
import RNS

from rtranslator.core.language_manager import LanguageManager
from rtranslator.core.models import TranslationRequest
from rtranslator.core.translator import TranslationService
from rtranslator.engines.argos import (
    ArgosEngine,
    SourceLanguageNotAvailable,
    TargetLanguageNotAvailable,
    TranslationNotAvailable,
)
from rtranslator.engines.engine_manager import EngineManager
from rtranslator.cli.arguments import create_parser, validate_args
from rtranslator.files.file_handler import FileHandler
from rtranslator.network.identity_manager import IdentityManager
from rtranslator.network.client import (
    TranslationClient,
    RemoteTranslationError,
)
from rtranslator.network.server import TranslationServer
from rtranslator.security.access_control import AccessControl

from rtranslator.cli.interface import (
    print_banner,
    print_info,
    print_success,
    print_error,
    print_language_table,
    translation_status,
)


def report_translation_error(error):
    """Display a user-friendly translation error."""

    # Errors returned by a remote translation server
    if isinstance(error, RemoteTranslationError):
        messages = {
            "INVALID_REQUEST": "The server rejected the translation request",
            "EMPTY_TEXT": "No text provided for translation",
            "SOURCE_LANGUAGE_NOT_AVAILABLE": (
                "Source language is not available on the server"
            ),
            "TARGET_LANGUAGE_NOT_AVAILABLE": (
                "Target language is not available on the server"
            ),
            "TRANSLATION_NOT_AVAILABLE": (
                "The requested language pair is not supported by the server"
            ),
            "TRANSLATION_FAILED": "The server could not complete the translation",
            "INTERNAL_ERROR": "The server encountered an internal error",
        }

        message = messages.get(
            error.code,
            "Remote translation error",
        )

        print_error(f"{message}: {error}")
        return

    # Local Argos translation errors
    if isinstance(error, SourceLanguageNotAvailable):
        print_error(f"Source language is not available: {error}")
        return

    if isinstance(error, TargetLanguageNotAvailable):
        print_error(f"Target language is not available: {error}")
        return

    if isinstance(error, TranslationNotAvailable):
        print_error(f"Translation pair is not available: {error}")
        return

    # Remote connection errors
    if isinstance(error, TimeoutError):
        print_error(
            "Connection timed out. Check that the server is running "
            "and reachable through Reticulum."
        )
        return

    if isinstance(error, ConnectionError):
        print_error(
            f"Could not communicate with the translation server: {error}"
        )
        return

    # File errors
    if isinstance(error, FileNotFoundError):
        print_error(f"File not found: {error}")
        return

    if isinstance(error, PermissionError):
        print_error(f"File access denied: {error}")
        return

    if isinstance(error, OSError):
        print_error(f"File operation failed: {error}")
        return

    # Unexpected errors
    print_error(f"Translation failed: {error}")


def has_requested_operation(args):
    """Return whether the user requested a CLI operation."""

    return any(
        (
            args.text,
            args.file,
            args.listen,
            args.init,
            args.print_identity,
            args.list_languages,
            args.available_languages,
            args.install_language,
            args.uninstall_language,
            args.import_language,
            args.download_language,
        )
    )


def initialize_environment():
    """Create the rTranslator user directory, identity, and access list."""

    try:
        RNS.Reticulum()

        identity_manager = IdentityManager()
        access_control = AccessControl()

        config_dir = identity_manager.identity_path.parent
        directory_exists = config_dir.exists()
        identity_exists = identity_manager.identity_path.exists()
        access_file_exists = access_control.file_path.exists()

        identity = identity_manager.load_or_create()

        if not access_file_exists:
            access_control.file_path.touch(mode=0o600)

        destination_hash = RNS.Destination.hash(
            identity,
            "rtranslator",
            "translation",
        )

        print_info("rTranslator initialization")
        print_info(
            f"Configuration directory {'already exists' if directory_exists else 'created'}:"
        )
        print(config_dir)

        print_info(
            f"Reticulum identity {'already exists' if identity_exists else 'created'}:"
        )
        print(identity_manager.identity_path)

        print_info(
            f"Access control file {'already exists' if access_file_exists else 'created'}:"
        )
        print(access_control.file_path)

        print_info("Local Reticulum Identity")
        print(identity.hash.hex())

        print_info("Translation Service Destination")
        print(destination_hash.hex())

        print_success("Initialization completed successfully")

    except Exception as error:
        print_error(str(error))


def print_identity():
    """Initialize Reticulum and display the local identity and service hash."""

    try:
        RNS.Reticulum()

        identity = IdentityManager().load_or_create()

        destination_hash = RNS.Destination.hash(
            identity,
            "rtranslator",
            "translation",
        )

        print_info("Local Reticulum Identity")
        print(identity.hash.hex())

        print_info("Translation Service Destination")
        print(destination_hash.hex())

    except Exception as error:
        print_error(str(error))


def run_server(args):
    """Initialize and run the translation server."""

    try:
        RNS.Reticulum()

        identity = IdentityManager().load_or_create()

        engine_manager = EngineManager()
        engine_manager.register_engine("argos", ArgosEngine())

        translation_service = TranslationService(engine_manager)

        if args.no_auth:
            allowed_clients = None
            print_info("Client authorization disabled")

        else:
            access_control = AccessControl(
                file_path=args.auth
            )
            allowed_clients = access_control.load_allowed_clients()

            print_info(
                f"Authorized clients loaded: {len(allowed_clients)}"
            )

            if not allowed_clients:
                print_info(
                    "Authorization list is empty. "
                    "All incoming requests will be rejected."
                )

        server = TranslationServer(
            identity=identity,
            translation_service=translation_service,
            allowed_clients=allowed_clients,
            no_auth=args.no_auth,
        )

        server.announce()

        print_success("Translation server started")
        print_info("Translation Service Destination")
        print(server.destination.hash.hex())
        print_info("Waiting for incoming connections...")

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print_info("Translation server stopped")

    except Exception as error:
        print_error(str(error))


def manage_languages(args):
    """Handle language package management operations."""

    language_manager = LanguageManager()

    if args.list_languages:
        packages = language_manager.list_installed()
        print_language_table(packages, "Installed language packages")
        return

    if args.available_languages:
        packages = language_manager.list_available()
        print_language_table(packages, "Available language packages")
        return

    if args.install_language:
        from_code, to_code = args.install_language

        try:
            language_manager.install(from_code, to_code)
            print_success(
                f"Language package {from_code} -> {to_code} installed"
            )
        except ValueError as error:
            print_error(str(error))
        return

    if args.uninstall_language:
        from_code, to_code = args.uninstall_language

        try:
            language_manager.uninstall(from_code, to_code)
            print_success(
                f"Language package {from_code} -> {to_code} uninstalled"
            )
        except ValueError as error:
            print_error(str(error))
        return

    if args.import_language:
        try:
            language_manager.import_package(args.import_language)
            print_success(
                f"Language package imported: {args.import_language}"
            )
        except (FileNotFoundError, ValueError) as error:
            print_error(str(error))
        return

    if args.download_language:
        from_code, to_code = args.download_language

        try:
            download_path = language_manager.download(
                from_code,
                to_code,
            )

            print_success(
                f"Language package downloaded: {download_path}"
            )

        except (ValueError, OSError) as error:
            print_error(str(error))


def create_translation_engine():
    """Create and configure the local translation service."""

    engine_manager = EngineManager()
    engine_manager.register_engine("argos", ArgosEngine())

    return TranslationService(engine_manager)


def translate_remote(args, request):
    """Send a translation request to a remote Reticulum server."""

    RNS.Reticulum()

    identity = IdentityManager().load_or_create()
    translation_client = TranslationClient(identity)

    return translation_client.translate(
        args.remote,
        request,
    )


def translate_local(request):
    """Translate a request using the local Argos engine."""

    translation_service = create_translation_engine()
    return translation_service.translate(request)


def run_translation(args):
    """Read input, perform translation and handle the output."""

    file_handler = FileHandler()

    try:
        if args.text:
            text = args.text
        else:
            text = file_handler.read_file(args.file)

        request = TranslationRequest(
            text=text,
            source_language=args.source,
            target_language=args.dest,
        )

        if args.remote:
            status_message = (
                "Translating file through remote server..."
                if args.file
                else "Contacting translation server..."
            )
        else:
            status_message = (
                "Translating file..."
                if args.file
                else "Translating..."
            )

        with translation_status(status_message):
            if args.remote:
                response = translate_remote(args, request)
            else:
                response = translate_local(request)

        if args.output:
            file_handler.write_file(
                args.output,
                response.translated_text,
            )
            print_success(
                f"Translation saved to {args.output}"
            )
        else:
            print(response.translated_text)

    except Exception as error:
        report_translation_error(error)


def main():
    """Parse arguments and dispatch the requested operation."""

    parser = create_parser()
    args = parser.parse_args()

    validate_args(args, parser)

    if not has_requested_operation(args):
        parser.print_help()
        parser.exit()

    print_banner()

    if args.init:
        initialize_environment()

    elif args.print_identity:
        print_identity()

    elif args.listen:
        run_server(args)

    elif (
        args.list_languages
        or args.available_languages
        or args.install_language
        or args.uninstall_language
        or args.import_language
        or args.download_language
    ):
        manage_languages(args)

    elif args.text or args.file:
        run_translation(args)


if __name__ == "__main__":
    main()
