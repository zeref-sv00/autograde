"""Command-line entry point for `autograde`.

The CLI does not contain any Git logic. It only parses arguments, calls the
pure check functions in :mod:`autograde.checks`, prints the formatted output,
and computes the exit code. See ``specs/spec-001-autograde.md``.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from autograde.checks import run_all_checks


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser used by :func:`main`."""
    parser = argparse.ArgumentParser(
        prog="autograde",
        description=(
            "Inspect a Git repository and report whether a set of required "
            "conditions hold."
        ),
    )
    parser.add_argument(
        "repo_path",
        type=Path,
        help="Path to the target Git repository.",
    )
    return parser


def _format_line(check_id: str, ok: bool, description: str) -> str:
    marker = "PASS" if ok else "FAIL"
    return f"{marker}  {check_id:<26}  {description}"


def main(argv: list[str] | None = None) -> int:
    """Run the autograde CLI.

    Returns the process exit code: ``0`` if every check passes, ``1``
    otherwise.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    results = run_all_checks(args.repo_path)
    for result in results:
        print(_format_line(result.id, result.ok, result.description))

    passed = sum(1 for r in results if r.ok)
    total = len(results)
    print(f"Result: {passed}/{total} checks passed.")
    return 0 if passed == total else 1
