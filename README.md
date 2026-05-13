# autograde

A small command-line tool that inspects a target Git repository and reports
whether a set of required conditions hold.

It was built for **Assignment 2** of the *Modern Software Development
Practices* course following the workflow described in Chapter 4 of the book:
behavior is described in a spec, then turned into executable tests, and only
then implemented.

## Quick start

```bash
git clone https://github.com/zeref-sv00/autograde.git
cd autograde
uv sync
uv run autograde path/to/some/repo
```

Example output:

```text
PASS  repo_is_git                 The target path is the working tree of a Git repository.
PASS  main_branch_exists          The local branch 'main' exists in the repository.
FAIL  feature_branch_on_remote    The remote-tracking branch 'origin/feature' exists.
PASS  file1_on_main               The file 'file1.txt' exists in the tree of 'main'.
PASS  working_tree_clean          The working tree has no uncommitted changes or untracked files.
PASS  origin_remote_configured    A remote named 'origin' is configured.
Result: 5/6 checks passed.
```

The process exits with status code `0` if every check passes and `1` if any
check fails.

## Checks

| ID | Description |
| --- | --- |
| `repo_is_git` | The target path is the working tree of a Git repository. |
| `main_branch_exists` | The local branch `main` exists. |
| `feature_branch_on_remote` | The remote-tracking branch `origin/feature` exists. |
| `file1_on_main` | The file `file1.txt` exists in the tree of `main`. |
| `working_tree_clean` | The working tree has no uncommitted or untracked changes. |
| `origin_remote_configured` | A remote named `origin` is configured. |

The full behavior is documented in
[`specs/spec-001-autograde.md`](specs/spec-001-autograde.md).

## Running the test suite

```bash
uv sync
uv run pytest -v
```

All 27 tests should pass. The suite is split into two files:

- `tests/test_checks.py` exercises each pure check function in
  `autograde.checks`, covering both the passing and failing path of every
  condition.
- `tests/test_cli.py` exercises the CLI through `autograde.cli.main`, covering
  exit codes, formatted output, and argument parsing.

Test helpers in `tests/helpers.py` build throwaway Git repositories under
pytest's `tmp_path` fixture so the tests never depend on the network or on the
user's `~/.gitconfig`.

## Project layout

```text
autograde/
├── AGENTS.md                          Repository-level guidance for AI agents.
├── README.md                          This file.
├── pyproject.toml                     Project metadata and pytest config.
├── specs/
│   └── spec-001-autograde.md          Spec describing the behavior of `autograde`.
├── src/
│   └── autograde/
│       ├── __init__.py                Re-exports the CLI entry point.
│       ├── __main__.py                Supports `python -m autograde`.
│       ├── checks.py                  Pure check functions + `CheckResult`.
│       └── cli.py                     Argument parsing and output formatting.
└── tests/
    ├── conftest.py                    Shared fixtures.
    ├── helpers.py                     Helpers to build throwaway repositories.
    ├── test_checks.py                 Tests for the pure check functions.
    └── test_cli.py                    Tests for the CLI entry point.
```

## How this project was built

- **Spec first.** `specs/spec-001-autograde.md` was written before any code.
- **Tests second.** `tests/test_checks.py` and `tests/test_cli.py` encode the
  spec as executable checks. They were written before the implementation.
- **Implementation third.** `src/autograde/` was written to make the tests
  pass, with the CLI strictly orchestrating and all Git logic isolated in
  `checks.py`.
- **Agent guidance fourth.** `AGENTS.md` records the conventions an AI coding
  agent must follow when extending the project so future sessions stay
  consistent.

## License

This project is provided as coursework. No license is granted for commercial
reuse.
