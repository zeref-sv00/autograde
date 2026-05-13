# Spec 001: Autograde repository checker

## Behavior

`autograde` is a command-line tool that inspects a target Git repository and
reports whether a set of required conditions hold. It is invoked with a single
positional argument: the path to the target repository.

```text
autograde <path-to-repo>
```

For each check, the tool prints a single line of the form:

```text
PASS  <check-id>  <human-readable description>
FAIL  <check-id>  <human-readable description>
```

After the per-check lines, the tool prints a summary line of the form:

```text
Result: <passed>/<total> checks passed.
```

The process exits with status code `0` if all checks pass and `1` if any check
fails.

The following checks are implemented:

- `repo_is_git`: the path exists, is a directory, and is the working tree of a
  Git repository (the same condition that `git rev-parse --is-inside-work-tree`
  returns `true` for).
- `main_branch_exists`: the local branch `main` exists in the repository.
- `feature_branch_on_remote`: the remote-tracking reference `origin/feature`
  exists in the repository. This implies that someone has fetched or pushed the
  `feature` branch through an `origin` remote.
- `file1_on_main`: the file `file1.txt` exists in the tree pointed to by the
  `main` branch (so `git show main:file1.txt` succeeds).
- `working_tree_clean`: the working tree has no uncommitted changes and no
  untracked files (`git status --porcelain` returns an empty output).
- `origin_remote_configured`: a remote named `origin` is configured for the
  repository (`git remote get-url origin` returns a non-empty URL).

## Constraints

- The tool MUST be implemented in Python and packaged as a `uv` project with a
  `src/` layout. The package name is `autograde`.
- The tool MUST be invocable as `uv run autograde <path>` from the project root.
- Dependencies MUST be managed with `uv` and recorded in `pyproject.toml`.
- Tests MUST be written with `pytest` and live under `tests/`.
- The tool MUST shell out to `git` via `subprocess`. It MUST NOT depend on
  `GitPython`, `pygit2`, or any other Git library.
- Each check MUST be implemented as a pure function in `src/autograde/checks.py`
  that takes the path to a repository and returns a `CheckResult` named tuple
  (or equivalent dataclass) with three fields: `id` (str), `ok` (bool) and
  `description` (str).
- The CLI in `src/autograde/cli.py` MUST only orchestrate: parse arguments,
  call each check in order, print the formatted output, and compute the exit
  code. It MUST NOT contain Git logic.
- Tests MUST cover both the happy path and the failure path of every check.
- Tests MUST build their own throwaway Git repositories under
  `tempfile.TemporaryDirectory`. They MUST NOT depend on the network, on the
  user's `~/.gitconfig`, or on any pre-existing repository on disk.

## Out of scope

- Checking remote branches other than `origin/feature`.
- Authenticating against GitHub or any other forge.
- Modifying the target repository in any way (the tool is read-only).
- Reading or validating the content of `file1.txt` (the spec only requires the
  file to exist on `main`).
- Pretty-printing with colors or progress bars.
