from __future__ import annotations

import argparse
from pathlib import Path

from .duplicate_finder import DuplicateReport, find_duplicates


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find duplicate files in a directory tree."
    )
    parser.add_argument(
        "root",
        nargs="?",
        default=".",
        help="Directory to scan. Default: current directory.",
    )
    parser.add_argument(
        "--min-size",
        type=int,
        default=0,
        help="Skip files smaller than this many bytes.",
    )
    parser.add_argument(
        "--ext",
        action="append",
        default=[],
        help="Filter by extension. Can be passed more than once, for example --ext .txt --ext .log",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden files and directories whose names start with a dot.",
    )
    return parser


def normalize_extensions(values: list[str]) -> set[str] | None:
    if not values:
        return None
    normalized = set()
    for value in values:
        normalized.add(value.lower() if value.startswith(".") else f".{value.lower()}")
    return normalized


def print_report(report: DuplicateReport) -> None:
    print(f"Scanned files: {report.scanned_files}")
    print(f"Duplicate groups: {len(report.duplicate_groups)}")
    print(f"Duplicate files: {report.duplicate_file_count}")
    print(f"Wasted bytes: {report.wasted_bytes}")

    if not report.duplicate_groups:
        print("No duplicate files found.")
        return

    for index, group in enumerate(report.duplicate_groups, start=1):
        print(
            f"\nGroup {index} | SHA-256: {group.file_hash} | "
            f"size={group.size} bytes | copies={len(group.paths)}"
        )
        for path in group.paths:
            print(f" - {path}")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    root = Path(args.root).resolve()

    if not root.exists():
        print(f"Error: directory not found: {root}")
        return 1

    if not root.is_dir():
        print(f"Error: expected a directory: {root}")
        return 1

    report = find_duplicates(
        root,
        min_size=args.min_size,
        extensions=normalize_extensions(args.ext),
        include_hidden=args.include_hidden,
    )
    print_report(report)
    return 0
