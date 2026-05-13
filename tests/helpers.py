"""Test helpers for building throwaway Git repositories.

All helpers operate against a `Path` provided by the caller (typically pytest's
`tmp_path` fixture). They MUST NOT touch any directory outside that path.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run `git -C <repo> <args>` and return the completed process.

    Raises `subprocess.CalledProcessError` if the command exits non-zero.
    """
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def init_repo(repo: Path, *, branch: str = "main") -> None:
    """Initialize a Git repository in `repo` on `branch`.

    The repository is configured with a deterministic identity so commits do
    not depend on the user's global `~/.gitconfig`. GPG signing is disabled
    for the same reason.
    """
    repo.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "init", "-b", branch, str(repo)],
        check=True,
        capture_output=True,
    )
    run_git(repo, "config", "user.email", "tester@example.com")
    run_git(repo, "config", "user.name", "Tester")
    run_git(repo, "config", "commit.gpgsign", "false")


def commit_file(repo: Path, name: str, content: str, message: str) -> str:
    """Create or overwrite `name` with `content`, stage and commit it.

    Returns the SHA of the resulting commit.
    """
    (repo / name).write_text(content)
    run_git(repo, "add", name)
    run_git(repo, "commit", "-m", message)
    return run_git(repo, "rev-parse", "HEAD").stdout.strip()
