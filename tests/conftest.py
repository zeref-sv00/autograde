"""Shared pytest fixtures for the autograde test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.helpers import commit_file, init_repo


@pytest.fixture
def empty_repo(tmp_path: Path) -> Path:
    """A Git repository initialized on `main` with no commits."""
    init_repo(tmp_path)
    return tmp_path


@pytest.fixture
def repo_with_main_and_file1(tmp_path: Path) -> Path:
    """A Git repository with a single commit on `main` containing `file1.txt`."""
    init_repo(tmp_path)
    commit_file(tmp_path, "file1.txt", "first line\n", "Add file1.txt")
    return tmp_path
