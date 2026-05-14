import subprocess
from pathlib import Path

from autograde.checker import evaluate_repository


def test_all_required_conditions_pass(tmp_path):
    remote = _init_repo(tmp_path / "remote", bare=True)
    repo = _init_repo(tmp_path / "repo")
    _git(repo, "remote", "add", "origin", str(remote))
    _write(repo / "file1.txt", "present\n")
    _git(repo, "add", "file1.txt")
    _commit(repo, "add required file")
    _git(repo, "push", "-u", "origin", "main")
    _git(repo, "checkout", "-b", "feature")
    _write(repo / "feature.txt", "feature\n")
    _git(repo, "add", "feature.txt")
    _commit(repo, "add feature file")
    _git(repo, "push", "-u", "origin", "feature")

    result = evaluate_repository(repo)

    assert result.passed is True
    assert [check.passed for check in result.checks] == [True, True, True, True]


def test_reports_non_git_repository(tmp_path):
    result = evaluate_repository(tmp_path)

    assert result.passed is False
    assert [check.passed for check in result.checks] == [False, False, False, False]
    assert result.checks[0].detail == f"{tmp_path} is not a Git repository"


def test_remote_url_all_required_conditions_pass(tmp_path):
    remote = _remote_with_main_file_and_feature(tmp_path)

    result = evaluate_repository(remote.as_uri())

    assert result.passed is True
    assert [check.passed for check in result.checks] == [True, True, True, True]


def test_reports_missing_main_branch(tmp_path):
    repo = _init_repo(tmp_path / "repo", initial_branch="trunk")
    _write(repo / "file1.txt", "present\n")
    _git(repo, "add", "file1.txt")
    _commit(repo, "add required file")

    result = evaluate_repository(repo)

    assert result.checks[1].passed is False
    assert "main" in result.checks[1].detail


def test_reports_missing_remote_feature_branch(tmp_path):
    repo = _repo_with_main_and_file(tmp_path)

    result = evaluate_repository(repo)

    assert result.checks[2].passed is False
    assert "origin/feature" in result.checks[2].detail


def test_reports_missing_file_on_main(tmp_path):
    repo = _init_repo(tmp_path / "repo")
    _write(repo / "other.txt", "present\n")
    _git(repo, "add", "other.txt")
    _commit(repo, "add other file")

    result = evaluate_repository(repo)

    assert result.checks[3].passed is False
    assert "file1.txt" in result.checks[3].detail


def _repo_with_main_and_file(tmp_path: Path) -> Path:
    repo = _init_repo(tmp_path / "repo")
    _write(repo / "file1.txt", "present\n")
    _git(repo, "add", "file1.txt")
    _commit(repo, "add required file")
    return repo


def _remote_with_main_file_and_feature(tmp_path: Path) -> Path:
    remote = _init_repo(tmp_path / "remote", bare=True)
    repo = _init_repo(tmp_path / "repo")
    _git(repo, "remote", "add", "origin", str(remote))
    _write(repo / "file1.txt", "present\n")
    _git(repo, "add", "file1.txt")
    _commit(repo, "add required file")
    _git(repo, "push", "-u", "origin", "main")
    _git(repo, "checkout", "-b", "feature")
    _write(repo / "feature.txt", "feature\n")
    _git(repo, "add", "feature.txt")
    _commit(repo, "add feature file")
    _git(repo, "push", "-u", "origin", "feature")
    return remote


def _init_repo(path: Path, *, bare: bool = False, initial_branch: str = "main") -> Path:
    if bare:
        path.mkdir()
        _run("git", "init", "--bare", str(path))
    else:
        path.mkdir()
        _run("git", "init", "--initial-branch", initial_branch, str(path))
    return path


def _write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _commit(repo: Path, message: str) -> None:
    _git(
        repo,
        "-c",
        "user.name=Autograde Tests",
        "-c",
        "user.email=autograde@example.test",
        "commit",
        "-m",
        message,
    )


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return _run("git", "-C", str(repo), *args)


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, check=True, capture_output=True, text=True)
