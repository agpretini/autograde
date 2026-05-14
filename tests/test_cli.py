from autograde.cli import main


def test_cli_prints_failures_for_non_git_repository(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr("sys.argv", ["autograde", str(tmp_path)])

    exit_code = main()

    output = capsys.readouterr().out
    assert exit_code == 1
    assert "fail: git repository" in output
