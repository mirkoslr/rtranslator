
from rtranslator.cli.arguments import create_parser, validate_args
from rtranslator.cli.interface import print_banner, print_info


def main():
    parser = create_parser()
    args = parser.parse_args()

    validate_args(args, parser)

    # Show help if no operation was specified
    if not (args.text or args.file or args.listen or args.print_identity):
        parser.print_help()
        parser.exit()

    print_banner()

    # Temporary operation placeholders
    if args.print_identity:
        print_info("Identity information requested")

    elif args.listen:
        print_info("Node listening mode selected")

    elif args.text or args.file:
        print_info("Translation mode selected")


if __name__ == "__main__":
    main()

