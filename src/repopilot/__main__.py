
import argparse
from pathlib import Path

from repopilot.engine import RepoPilotEngine


def main():
    parser = argparse.ArgumentParser(
        description="RepoPilot - AI Software Engineering Agent"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    index_parser = subparsers.add_parser(
        "index",
        help="Index a Python repository"
    )

    index_parser.add_argument(
        "repository",
        nargs="?",
        type=Path,
        default=Path("."),
        help="Path to the repository"
    )

    index_parser.add_argument(
        "--storage",
        type=Path,
        default=Path(".repopilot"),
        help="Directory to save the vector index"
    )

    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a question about an indexed repository"
    )

    ask_parser.add_argument(
        "query",
        help="Question about the repository"
    )

    ask_parser.add_argument(
        "--storage",
        type=Path,
        default=Path(".repopilot"),
        help="Directory containing the saved vector index"
    )

    args = parser.parse_args()

    try:
        engine = RepoPilotEngine()

        if args.command == "index":

            print("Indexing repository...")

            count = engine.index_repository(
                args.repository,
                storage_path=args.storage
                )

            engine.save_index(args.storage)

            print(f"Successfully indexed {count} code chunks.")
            print(f"Index saved at: {args.storage.resolve()}")

        elif args.command == "ask":

            print("Loading repository index...")

            engine.load_index(args.storage)

            print("Searching repository...")

            answer = engine.ask(args.query)

            print("\nRepoPilot Answer:")
            print(answer)

    except (RuntimeError, ValueError, OSError) as error:
        print(f"\nError: {error}")


if __name__ == "__main__":
    main()
