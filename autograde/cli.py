import argparse

from autograde.checker import evaluate_repository


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate whether a target Git repository meets required conditions."
    )
    parser.add_argument("repository", help="Path or Git URL for the target repository")
    parser.add_argument("--main-branch", default="main", help="Main branch name")
    parser.add_argument("--feature-branch", default="feature", help="Feature branch name")
    parser.add_argument("--remote", default="origin", help="Remote name")
    parser.add_argument("--required-file", default="file1.txt", help="File required on main")
    args = parser.parse_args()

    result = evaluate_repository(
        args.repository,
        main_branch=args.main_branch,
        feature_branch=args.feature_branch,
        remote=args.remote,
        required_file=args.required_file,
    )

    for check in result.checks:
        status = "pass" if check.passed else "fail"
        print(f"{status}: {check.name} - {check.detail}")

    return 0 if result.passed else 1
