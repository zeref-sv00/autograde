"""autograde — inspect a Git repository and check required conditions.

The public surface of the package is intentionally small:

- :func:`main` is the CLI entry point referenced by
  ``[project.scripts] autograde = "autograde:main"``.
- :mod:`autograde.checks` exposes the pure check functions and the
  :class:`CheckResult` dataclass.
"""

from autograde.cli import main

__all__ = ["main"]
