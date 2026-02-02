"""CLI entry point for photo-unstacker."""

import argparse
from pathlib import Path

from .organizer import plan_moves, execute_moves


def main():
    parser = argparse.ArgumentParser(
        description="Unstack photos with same filename but different capture times"
    )
    parser.add_argument("source", type=Path, help="Source directory containing photos")
    parser.add_argument(
        "--threshold",
        type=float,
        default=3.0,
        help="Time threshold in seconds for clustering (default: 3.0)",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Actually move files (default is dry-run)",
    )

    args = parser.parse_args()

    if not args.source.is_dir():
        print(f"Error: {args.source} is not a directory")
        return 1

    moves = plan_moves(args.source, args.threshold)

    if not moves:
        print("No files need to be unstacked.")
        return 0

    print(f"{'Executing' if args.execute else 'Planning'} {len(moves)} file moves:\n")
    execute_moves(moves, dry_run=not args.execute)

    if not args.execute:
        print("\nRun with --execute to apply changes.")

    return 0


if __name__ == "__main__":
    exit(main())
