from __future__ import annotations

import argparse
import sys
from pathlib import Path

from repo_onboarding_bot.generator import generate_onboarding_report
from repo_onboarding_bot.scanner import scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repo-onboarding-bot",
        description="Generate a practical ONBOARDING.md guide for a repository.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Repository path to scan. Defaults to the current directory.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="ONBOARDING.md",
        help="Output Markdown path. Use '-' to print to stdout.",
    )
    parser.add_argument(
        "--max-files",
        type=int,
        default=250,
        help="Maximum files to include in the repository map.",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=5,
        help="Maximum directory depth to scan.",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden files and directories except known noise directories.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        profile = scan_repository(
            args.path,
            max_files=args.max_files,
            max_depth=args.max_depth,
            include_hidden=args.include_hidden,
        )
    except ValueError as error:
        parser.exit(2, f"{error}\n")

    report = generate_onboarding_report(profile)
    if args.output == "-":
        sys.stdout.write(report)
        return 0

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
