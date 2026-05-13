"""Entry point for ``python -m autograde``."""

from __future__ import annotations

import sys

from autograde.cli import main


if __name__ == "__main__":
    sys.exit(main())
