"""Behavioral tests for `autograde.checks`.

Each check has at least one passing test and one failing test, so the suite
exercises both branches of every condition described in
`specs/spec-001-autograde.md`.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from autograde.checks import (
    CheckResult,
    check_feature_branch_on_remote,
    check_file1_on_main,
    check_main_branch_exists,
    check_origin_remote_configured,
    check_repo_is_git,
    check_working_tree_clean,
    run_all_checks,
)
from tests.helpers import commit_file, init_repo, run_git


# ---------------------------------------------------------------------------
# CheckResult contract
# ---------------------------------------------------------------------------


def test_check_result_has_id_ok_and_description(empty_repo: Path) -> None:
    result = check_repo_is_git(empty_repo)
    assert isinstance(result, CheckResult)
    assert isinstance(result.id, str) and result.id
    assert isinstance(result.ok, bool)
    assert isinstance(result.description, str) and result.description


# ---------------------------------------------------------------------------
# check_repo_is_git
# ---------------------------------------------------------------------------


def test_repo_is_git_passes_for_initialized_repo(empty_repo: Path) -> None:
    result = check_repo_is_git(empty_repo)
    assert result.id == "repo_is_git"
    assert result.ok is True


def test_repo_is_git_fails_for_plain_directory(tmp_path: Path) -> None:
    result = check_repo_is_git(tmp_path)
    assert result.ok is False


def test_repo_is_git_fails_for_nonexistent_path(tmp_path: Path) -> None:
    result = check_repo_is_git(tmp_path / "does-not-exist")
    assert result.ok is False


# ---------------------------------------------------------------------------
# check_main_branch_exists
# ---------------------------------------------------------------------------


def test_main_branch_exists_passes_when_main_has_commits(
    repo_with_main_and_file1: Path,
) -> None:
    result = check_main_branch_exists(repo_with_main_and_file1)
    assert result.id == "main_branch_exists"
    assert result.ok is True


def test_main_branch_exists_fails_when_no_commits_yet(empty_repo: Path) -> None:
    # A fresh `git init -b main` has the branch name in HEAD but no ref under
    # refs/heads/ until the first commit is created.
    result = check_main_branch_exists(empty_repo)
    assert result.ok is False


def test_main_branch_exists_fails_when_only_master_exists(tmp_path: Path) -> None:
    init_repo(tmp_path, branch="master")
    commit_file(tmp_path, "file1.txt", "first line\n", "init")
    result = check_main_branch_exists(tmp_path)
    assert result.ok is False


# ---------------------------------------------------------------------------
# check_feature_branch_on_remote
# ---------------------------------------------------------------------------


def test_feature_branch_on_remote_passes_when_origin_feature_exists(
    repo_with_main_and_file1: Path,
) -> None:
    sha = run_git(repo_with_main_and_file1, "rev-parse", "main").stdout.strip()
    # Simulate a remote-tracking ref without any network IO.
    run_git(
        repo_with_main_and_file1,
        "update-ref",
        "refs/remotes/origin/feature",
        sha,
    )
    result = check_feature_branch_on_remote(repo_with_main_and_file1)
    assert result.id == "feature_branch_on_remote"
    assert result.ok is True


def test_feature_branch_on_remote_fails_when_only_local_feature_exists(
    repo_with_main_and_file1: Path,
) -> None:
    run_git(repo_with_main_and_file1, "branch", "feature")
    result = check_feature_branch_on_remote(repo_with_main_and_file1)
    assert result.ok is False


def test_feature_branch_on_remote_fails_when_no_feature_anywhere(
    repo_with_main_and_file1: Path,
) -> None:
    result = check_feature_branch_on_remote(repo_with_main_and_file1)
    assert result.ok is False


# ---------------------------------------------------------------------------
# check_file1_on_main
# ---------------------------------------------------------------------------


def test_file1_on_main_passes_when_file_is_committed_on_main(
    repo_with_main_and_file1: Path,
) -> None:
    result = check_file1_on_main(repo_with_main_and_file1)
    assert result.id == "file1_on_main"
    assert result.ok is True


def test_file1_on_main_fails_when_only_in_working_tree(empty_repo: Path) -> None:
    (empty_repo / "file1.txt").write_text("not committed yet\n")
    result = check_file1_on_main(empty_repo)
    assert result.ok is False


def test_file1_on_main_fails_when_only_in_other_branch(
    repo_with_main_and_file1: Path,
) -> None:
    # Remove file1 on main, then re-add it only on a feature branch.
    run_git(repo_with_main_and_file1, "rm", "file1.txt")
    run_git(repo_with_main_and_file1, "commit", "-m", "Remove file1")
    run_git(repo_with_main_and_file1, "switch", "-c", "feature")
    commit_file(
        repo_with_main_and_file1,
        "file1.txt",
        "on feature only\n",
        "Re-add file1 on feature",
    )
    run_git(repo_with_main_and_file1, "switch", "main")
    result = check_file1_on_main(repo_with_main_and_file1)
    assert result.ok is False


# ---------------------------------------------------------------------------
# check_working_tree_clean
# ---------------------------------------------------------------------------


def test_working_tree_clean_passes_when_no_changes(
    repo_with_main_and_file1: Path,
) -> None:
    result = check_working_tree_clean(repo_with_main_and_file1)
    assert result.id == "working_tree_clean"
    assert result.ok is True


def test_working_tree_clean_fails_with_untracked_file(
    repo_with_main_and_file1: Path,
) -> None:
    (repo_with_main_and_file1 / "stranger.txt").write_text("hi\n")
    result = check_working_tree_clean(repo_with_main_and_file1)
    assert result.ok is False


def test_working_tree_clean_fails_with_modified_tracked_file(
    repo_with_main_and_file1: Path,
) -> None:
    (repo_with_main_and_file1 / "file1.txt").write_text("changed\n")
    result = check_working_tree_clean(repo_with_main_and_file1)
    assert result.ok is False


# ---------------------------------------------------------------------------
# check_origin_remote_configured
# ---------------------------------------------------------------------------


def test_origin_remote_configured_passes_when_origin_is_added(
    repo_with_main_and_file1: Path,
) -> None:
    run_git(
        repo_with_main_and_file1,
        "remote",
        "add",
        "origin",
        "https://example.com/x.git",
    )
    result = check_origin_remote_configured(repo_with_main_and_file1)
    assert result.id == "origin_remote_configured"
    assert result.ok is True


def test_origin_remote_configured_fails_when_no_remote(
    repo_with_main_and_file1: Path,
) -> None:
    result = check_origin_remote_configured(repo_with_main_and_file1)
    assert result.ok is False


def test_origin_remote_configured_fails_when_only_upstream_remote(
    repo_with_main_and_file1: Path,
) -> None:
    run_git(
        repo_with_main_and_file1,
        "remote",
        "add",
        "upstream",
        "https://example.com/x.git",
    )
    result = check_origin_remote_configured(repo_with_main_and_file1)
    assert result.ok is False


# ---------------------------------------------------------------------------
# run_all_checks
# ---------------------------------------------------------------------------


EXPECTED_ORDER = (
    "repo_is_git",
    "main_branch_exists",
    "feature_branch_on_remote",
    "file1_on_main",
    "working_tree_clean",
    "origin_remote_configured",
)


def test_run_all_checks_returns_results_in_documented_order(
    repo_with_main_and_file1: Path,
) -> None:
    results = run_all_checks(repo_with_main_and_file1)
    assert tuple(r.id for r in results) == EXPECTED_ORDER


def test_run_all_checks_on_a_complete_repo_all_pass(tmp_path: Path) -> None:
    init_repo(tmp_path)
    commit_file(tmp_path, "file1.txt", "first line\n", "init")
    sha = run_git(tmp_path, "rev-parse", "main").stdout.strip()
    run_git(tmp_path, "update-ref", "refs/remotes/origin/feature", sha)
    run_git(tmp_path, "remote", "add", "origin", "https://example.com/x.git")
    results = run_all_checks(tmp_path)
    failing = [r for r in results if not r.ok]
    assert failing == [], failing


def test_run_all_checks_on_a_plain_directory_all_fail(tmp_path: Path) -> None:
    results = run_all_checks(tmp_path)
    assert all(not r.ok for r in results)
