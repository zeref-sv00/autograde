"""Pure check functions that inspect a Git repository.

Each function takes the path to a target repository and returns a
:class:`CheckResult`. The functions never raise on Git failures: if a Git
command exits non-zero (for example, because the path is not a repository),
the corresponding check returns ``ok=False`` rather than propagating an
exception. This keeps the CLI flow predictable.

All Git interaction goes through ``subprocess`` against the system ``git``
binary, as required by ``specs/spec-001-autograde.md``.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

__all__ = [
    "CheckResult",
    "check_repo_is_git",
    "check_main_branch_exists",
    "check_feature_branch_on_remote",
    "check_file1_on_main",
    "check_working_tree_clean",
    "check_origin_remote_configured",
    "run_all_checks",
]


@dataclass(frozen=True, slots=True)
class CheckResult:
    """The outcome of a single check.

    Attributes:
        id: A short, stable identifier (snake_case) used by the CLI and tests.
        ok: ``True`` if the check passed, ``False`` otherwise.
        description: A human-readable description of what the check verifies.
    """

    id: str
    ok: bool
    description: str


def _run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run ``git -C <repo> <args>`` capturing stdout/stderr.

    Unlike :func:`subprocess.run` with ``check=True``, this helper does not
    raise on non-zero exit codes. Callers must inspect ``returncode``.
    """
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
    )


def check_repo_is_git(repo: Path) -> CheckResult:
    description = "The target path is the working tree of a Git repository."
    repo = Path(repo)
    if not repo.exists() or not repo.is_dir():
        return CheckResult("repo_is_git", False, description)
    result = _run_git(repo, "rev-parse", "--is-inside-work-tree")
    ok = result.returncode == 0 and result.stdout.strip() == "true"
    return CheckResult("repo_is_git", ok, description)


def check_main_branch_exists(repo: Path) -> CheckResult:
    description = "The local branch 'main' exists in the repository."
    result = _run_git(Path(repo), "rev-parse", "--verify", "refs/heads/main")
    return CheckResult("main_branch_exists", result.returncode == 0, description)


def check_feature_branch_on_remote(repo: Path) -> CheckResult:
    description = "The remote-tracking branch 'origin/feature' exists."
    result = _run_git(
        Path(repo), "rev-parse", "--verify", "refs/remotes/origin/feature"
    )
    return CheckResult(
        "feature_branch_on_remote", result.returncode == 0, description
    )


def check_file1_on_main(repo: Path) -> CheckResult:
    description = "The file 'file1.txt' exists in the tree of 'main'."
    result = _run_git(Path(repo), "show", "main:file1.txt")
    return CheckResult("file1_on_main", result.returncode == 0, description)


def check_working_tree_clean(repo: Path) -> CheckResult:
    description = (
        "The working tree has no uncommitted changes or untracked files."
    )
    result = _run_git(Path(repo), "status", "--porcelain")
    ok = result.returncode == 0 and result.stdout == ""
    return CheckResult("working_tree_clean", ok, description)


def check_origin_remote_configured(repo: Path) -> CheckResult:
    description = "A remote named 'origin' is configured."
    result = _run_git(Path(repo), "remote", "get-url", "origin")
    ok = result.returncode == 0 and result.stdout.strip() != ""
    return CheckResult("origin_remote_configured", ok, description)


# Order matters: it is part of the CLI's public output contract.
_CHECKS: tuple[Callable[[Path], CheckResult], ...] = (
    check_repo_is_git,
    check_main_branch_exists,
    check_feature_branch_on_remote,
    check_file1_on_main,
    check_working_tree_clean,
    check_origin_remote_configured,
)


def run_all_checks(repo: Path) -> list[CheckResult]:
    """Run every check defined by the spec, in documented order."""
    repo = Path(repo)
    return [check(repo) for check in _CHECKS]
