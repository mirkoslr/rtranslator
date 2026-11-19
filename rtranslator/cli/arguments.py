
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

    # --print-identity is a standalone operation
    if args.print_identity and (
        args.text
        or args.file
        or args.listen
        or args.remote
        or args.auth
        or args.no_auth
    ):
        parser.error("--print-identity cannot be combined with other operations")
    
    if args.listen and (
        args.text
        or args.file
        or args.output
        or args.remote
        or args.dest
    ):
        parser.error("The listen option cannot be combined with translation options")



def main():
    parser = create_parser()
    args = parser.parse_args()
    validate_args(args, parser)

    # Show help if no operation was specified
    if not (args.text or args.file or args.listen or args.print_identity):
        parser.print_help()
        parser.exit()

    print(args)


if __name__ == "__main__":
    main()
