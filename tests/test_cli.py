"""Behavioral tests for the `autograde` CLI."""

from __future__ import annotations

from pathlib import Path

import pytest

from autograde.cli import main as cli_main
from tests.helpers import commit_file, init_repo, run_git


def _build_passing_repo(repo: Path) -> None:
    """Set up `repo` so that every check defined in the spec passes."""
    init_repo(repo)
    commit_file(repo, "file1.txt", "first line\n", "init")
    sha = run_git(repo, "rev-parse", "main").stdout.strip()
    run_git(repo, "update-ref", "refs/remotes/origin/feature", sha)
    run_git(repo, "remote", "add", "origin", "https://example.com/x.git")


def test_cli_exits_zero_when_every_check_passes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _build_passing_repo(tmp_path)
    exit_code = cli_main([str(tmp_path)])
    captured = capsys.readouterr()
    assert exit_code == 0, captured.out
    assert "Result: 6/6 checks passed." in captured.out


def test_cli_exits_one_when_any_check_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A plain directory fails every check.
    exit_code = cli_main([str(tmp_path)])
    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Result: 0/6 checks passed." in captured.out


def test_cli_prints_one_line_per_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _build_passing_repo(tmp_path)
    cli_main([str(tmp_path)])
    captured = capsys.readouterr()
    pass_lines = [line for line in captured.out.splitlines() if line.startswith("PASS")]
    assert len(pass_lines) == 6


def test_cli_marks_failing_checks_with_fail(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A freshly initialized repo has no commits, no main ref, no feature on
    # origin, no file1.txt on main, and no origin remote -> 4 FAILs. The
    # working tree is empty so `working_tree_clean` legitimately PASSes.
    init_repo(tmp_path)
    cli_main([str(tmp_path)])
    captured = capsys.readouterr()
    fail_lines = [line for line in captured.out.splitlines() if line.startswith("FAIL")]
    assert len(fail_lines) == 4
    expected_fail_ids = {
        "main_branch_exists",
        "feature_branch_on_remote",
        "file1_on_main",
        "origin_remote_configured",
    }
    for check_id in expected_fail_ids:
        assert any(check_id in line for line in fail_lines), check_id


def test_cli_rejects_missing_positional_argument(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as info:
        cli_main([])
    assert info.value.code != 0
