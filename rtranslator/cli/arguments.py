"""Command-line argument parsing and validation.

Define the command-line interface for rTranslator, configure the
available options, and validate the arguments supplied by the user.
"""

import argparse

class CustomArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage()
        self.exit(2, f"ERROR: {message}\n")


def create_parser():
    parser = CustomArgumentParser(
        prog="rtranslator",
        description="Decentralized translation over Reticulum",
        formatter_class=argparse.HelpFormatter,
    )

    # Translation input
    input_group = parser.add_mutually_exclusive_group()

    input_group.add_argument(
        "-t",
        "--text",
        type=str,
        metavar="TEXT",
        help="Text to translate",
    )

    input_group.add_argument(
        "-f",
        "--file",
        type=str,
        metavar="FILE",
        help="File containing the text to translate",
    )

    # Translation output
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        metavar="FILE",
        help="Save translated text to a file",
    )

    # Languages
    parser.add_argument(
        "-s",
        "--source",
        type=str,
        metavar="LANG",
        default="auto",
        help="Source language (use 'auto' for automatic detection)",
    )

    parser.add_argument(
        "-d",
        "--dest",
        type=str,
        metavar="LANG",
        required=False,
        help="Destination language",
    )

    # Language package management
    language_group = parser.add_mutually_exclusive_group()

    language_group.add_argument(
        "--list-languages",
        action="store_true",
        help="List installed language packages",
    )

    language_group.add_argument(
        "--available-languages",
        action="store_true",
        help="List available language packages",
    )

    language_group.add_argument(
        "--install-language",
        nargs=2,
        metavar=("SOURCE", "TARGET"),
        help="Install a language package",
    )

    language_group.add_argument(
        "--uninstall-language",
        nargs=2,
        metavar=("SOURCE", "TARGET"),
        help="Uninstall a language package",
    )

    language_group.add_argument(
        "--import-language",
        metavar="FILE",
        help="Import a local Argos language package (.argosmodel)",
    )

    language_group.add_argument(
        "--download-language",
        nargs=2,
        metavar=("SOURCE", "TARGET"),
        help="Download a language package without installing it",
    )

    # Remote translation
    parser.add_argument(
        "-r",
        "--remote",
        type=str,
        metavar="HASH",
        help="Remote Reticulum translation server",
    )

    # Identity
    parser.add_argument(
        "-p",
        "--print-identity",
        action="store_true",
        help="Print local Reticulum identity",
    )

    # Initialization
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize the rTranslator user environment",
    )

    # Server
    parser.add_argument(
        "-l",
        "--listen",
        action="store_true",
        help="Start the translation server",
    )

    parser.add_argument(
        "-n",
        "--no-auth",
        action="store_true",
        help="Disable client authorization on the server",
    )

    # Authorization management
    parser.add_argument(
        "-a",
        "--auth",
        type=str,
        metavar="FILE",
        help="Path to the authorized nodes list",
    )

    return parser


def validate_args(args, parser):

    # Destination language is required for translation
    if (args.text or args.file) and not args.dest:
        parser.error("Destination language is required (-d, --dest)")

    # --auth and --no-auth are mutually exclusive
    if args.auth and args.no_auth:
        parser.error("--auth and --no-auth cannot be used together")

    # --no-auth requires --listen
    if args.no_auth and not args.listen:
        parser.error("--no-auth can only be used with --listen")

    # --auth requires --listen
    if args.auth and not args.listen:
        parser.error("--auth can only be used with --listen")

    # --init is a standalone operation
    if args.init and (
        args.text
        or args.file
        or args.output
        or args.remote
        or args.dest
        or args.listen
        or args.auth
        or args.no_auth
        or args.print_identity
        or args.list_languages
        or args.available_languages
        or args.install_language
        or args.uninstall_language
        or args.import_language
        or args.download_language
    ):
        parser.error("--init cannot be combined with other operations")


    # --print-identity is a standalone operation
    if args.print_identity and (
        args.text
        or args.file
        or args.listen
        or args.remote
        or args.auth
        or args.no_auth
        or args.list_languages
        or args.available_languages
        or args.install_language
        or args.uninstall_language
        or args.import_language
    ):
        parser.error("--print-identity cannot be combined with other operations")

    if args.listen and (
        args.text
        or args.file
        or args.output
        or args.remote
        or args.dest
        or args.list_languages
        or args.available_languages
        or args.install_language
        or args.uninstall_language
        or args.import_language
    ):
        parser.error(
            "The listen option cannot be combined with other operations"
        )

    # Language management operations are standalone
    language_management = (
        args.list_languages
        or args.available_languages
        or args.install_language
        or args.uninstall_language
        or args.import_language
    )

    if language_management and (
        args.text
        or args.file
        or args.output
        or args.dest
        or args.remote
        or args.listen
        or args.print_identity
        or args.auth
        or args.no_auth
        or args.download_language
    ):
        parser.error(
            "Language management options cannot be combined "
            "with other operations"
        )
