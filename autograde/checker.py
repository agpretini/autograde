from dataclasses import dataclass
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlparse


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class AutogradeResult:
    checks: tuple[Check, ...]

    @property
    def passed(self) -> bool:
        return all(check.passed for check in self.checks)


def evaluate_repository(
    repository: str | Path,
    *,
    main_branch: str = "main",
    feature_branch: str = "feature",
    remote: str = "origin",
    required_file: str = "file1.txt",
) -> AutogradeResult:
    repository_value = str(repository)
    if _looks_like_remote(repository_value):
        return _evaluate_remote_repository(
            repository_value,
            main_branch=main_branch,
            feature_branch=feature_branch,
            remote=remote,
            required_file=required_file,
        )

    repo_path = Path(repository)
    is_repo = _is_git_repository(repo_path)
    checks = [
        Check(
            "git repository",
            is_repo,
            f"{repo_path} is a Git repository"
            if is_repo
            else f"{repo_path} is not a Git repository",
        )
    ]

    if not is_repo:
        checks.extend(
            [
                Check("main branch", False, f"branch {main_branch!r} could not be checked"),
                Check(
                    "remote feature branch",
                    False,
                    f"remote branch {remote}/{feature_branch} could not be checked",
                ),
                Check(
                    "file on main",
                    False,
                    f"{required_file!r} on {main_branch!r} could not be checked",
                ),
            ]
        )
        return AutogradeResult(tuple(checks))

    main_exists = _ref_exists(repo_path, f"refs/heads/{main_branch}")
    checks.append(
        Check(
            "main branch",
            main_exists,
            f"branch {main_branch!r} exists"
            if main_exists
            else f"branch {main_branch!r} does not exist",
        )
    )

    remote_feature_ref = f"refs/remotes/{remote}/{feature_branch}"
    remote_feature_exists = _ref_exists(repo_path, remote_feature_ref)
    checks.append(
        Check(
            "remote feature branch",
            remote_feature_exists,
            f"remote branch {remote}/{feature_branch} exists"
            if remote_feature_exists
            else f"remote branch {remote}/{feature_branch} does not exist",
        )
    )

    file_exists = main_exists and _file_exists_on_branch(repo_path, main_branch, required_file)
    checks.append(
        Check(
            "file on main",
            file_exists,
            f"{required_file!r} exists on {main_branch!r}"
            if file_exists
            else f"{required_file!r} does not exist on {main_branch!r}",
        )
    )

    return AutogradeResult(tuple(checks))


def _evaluate_remote_repository(
    repository_url: str,
    *,
    main_branch: str,
    feature_branch: str,
    remote: str,
    required_file: str,
) -> AutogradeResult:
    is_repo = _remote_ref_exists(repository_url, "HEAD")
    checks = [
        Check(
            "git repository",
            is_repo,
            f"{repository_url} is a Git repository"
            if is_repo
            else f"{repository_url} is not a Git repository or is not reachable",
        )
    ]

    if not is_repo:
        checks.extend(
            [
                Check("main branch", False, f"branch {main_branch!r} could not be checked"),
                Check(
                    "remote feature branch",
                    False,
                    f"remote branch {remote}/{feature_branch} could not be checked",
                ),
                Check(
                    "file on main",
                    False,
                    f"{required_file!r} on {main_branch!r} could not be checked",
                ),
            ]
        )
        return AutogradeResult(tuple(checks))

    main_exists = _remote_branch_exists(repository_url, main_branch)
    checks.append(
        Check(
            "main branch",
            main_exists,
            f"branch {main_branch!r} exists"
            if main_exists
            else f"branch {main_branch!r} does not exist",
        )
    )

    remote_feature_exists = _remote_branch_exists(repository_url, feature_branch)
    checks.append(
        Check(
            "remote feature branch",
            remote_feature_exists,
            f"remote branch {remote}/{feature_branch} exists"
            if remote_feature_exists
            else f"remote branch {remote}/{feature_branch} does not exist",
        )
    )

    file_exists = main_exists and _remote_file_exists_on_branch(
        repository_url, main_branch, required_file
    )
    checks.append(
        Check(
            "file on main",
            file_exists,
            f"{required_file!r} exists on {main_branch!r}"
            if file_exists
            else f"{required_file!r} does not exist on {main_branch!r}",
        )
    )

    return AutogradeResult(tuple(checks))


def _is_git_repository(repo_path: Path) -> bool:
    result = _git(repo_path, "rev-parse", "--is-inside-work-tree")
    return result.returncode == 0 and result.stdout.strip() == "true"


def _ref_exists(repo_path: Path, ref: str) -> bool:
    return _git(repo_path, "show-ref", "--verify", "--quiet", ref).returncode == 0


def _file_exists_on_branch(repo_path: Path, branch: str, file_path: str) -> bool:
    return _git(repo_path, "cat-file", "-e", f"{branch}:{file_path}").returncode == 0


def _remote_branch_exists(repository_url: str, branch: str) -> bool:
    return _remote_ref_exists(repository_url, f"refs/heads/{branch}")


def _remote_ref_exists(repository_url: str, ref: str) -> bool:
    if ref == "HEAD":
        return _run_git("ls-remote", "--exit-code", repository_url).returncode == 0

    return _run_git("ls-remote", "--exit-code", repository_url, ref).returncode == 0


def _remote_file_exists_on_branch(repository_url: str, branch: str, file_path: str) -> bool:
    with tempfile.TemporaryDirectory(prefix="autograde-") as clone_dir:
        clone_result = _run_git(
            "clone",
            "--quiet",
            "--no-checkout",
            "--filter=blob:none",
            repository_url,
            clone_dir,
        )
        if clone_result.returncode != 0:
            return False

        return (
            _git(Path(clone_dir), "cat-file", "-e", f"origin/{branch}:{file_path}").returncode
            == 0
        )


def _git(repo_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return _run_git("-C", str(repo_path), *args)


def _run_git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        check=False,
        capture_output=True,
        text=True,
    )


def _looks_like_remote(value: str) -> bool:
    parsed = urlparse(value)
    if parsed.scheme in {"file", "git", "http", "https", "ssh"}:
        return True

    return "@" in value and ":" in value and not Path(value).exists()
