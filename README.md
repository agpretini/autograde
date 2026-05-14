# Autograde

Small Python CLI tool that inspects a target Git repository and reports whether
required conditions are met.

## Checks

- the target is a Git repository
- the `main` branch exists
- the `feature` branch exists on the `origin` remote
- `file1.txt` exists on `main`

## Usage

```bash
uv run python autograde.py https://github.com/OWNER/REPOSITORY
```

You can also check a local repository path:

```bash
uv run python autograde.py ../repo-existence-checker
```

Passing `.` checks the current folder. That only works if the current folder is
itself a Git repository.

Each check is printed as `pass` or `fail`. The command exits with status `0`
when every check passes and `1` when one or more checks fail.

Optional flags can override the defaults:

```bash
uv run python autograde.py https://github.com/OWNER/REPOSITORY --main-branch main --feature-branch feature --remote origin --required-file file1.txt
```

## Tests

```bash
uv run pytest
```
