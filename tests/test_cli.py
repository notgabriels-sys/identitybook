from pathlib import Path

from identitybook import cli


def write_spec(tmp_path: Path, state: str = "draft") -> Path:
    path = tmp_path / "identitybook.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"""
[identity]
title = "Example visual identity"
project = "Example Artist"
narrative = "Fictional identity narrative for local review only."
requirements_basis = "Fictional art-direction declarations, not a live brand audit."

[[colours]]
position = 1
id = "ink"
role = "Primary background"
hex = "#191817"
usage = "Fictional base field."
state = "locked"

[[colours]]
position = 2
id = "signal"
role = "Primary accent"
hex = "#A07850"
usage = "Fictional restrained accent."
state = "{state}"

[[type_roles]]
position = 1
id = "display"
role = "Display text"
font_families = ["Example Display", "Arial", "sans-serif"]
usage = "Fictional title treatment."
state = "locked"

[[motifs]]
position = 1
id = "grain"
label = "Fine grain"
guidance = "Fictional texture direction."
state = "{state}"
""".strip(),
        encoding="utf-8",
    )
    return path


def test_check_returns_incomplete_state_and_scope_boundary(tmp_path: Path, capsys) -> None:
    code = cli.main(["check", str(write_spec(tmp_path))])

    captured = capsys.readouterr()
    assert code == 2
    assert "INCOMPLETE" in captured.out
    assert "does not inspect or validate a logo" in captured.out


def test_locked_check_and_incomplete_build_have_distinct_exit_codes(tmp_path: Path, capsys) -> None:
    incomplete_spec = write_spec(tmp_path)
    locked_spec = write_spec(tmp_path / "locked", state="locked")
    output = tmp_path / "identity-guide"

    locked_code = cli.main(["check", str(locked_spec)])
    build_code = cli.main(["build", str(incomplete_spec), "--output", str(output)])
    rebuild_code = cli.main(["build", str(incomplete_spec), "--output", str(output)])

    captured = capsys.readouterr()
    assert locked_code == 0
    assert build_code == 2
    assert rebuild_code == 1
    assert (output / "identity-tokens.css").is_file()
    assert "output directory already exists" in captured.err


def test_missing_identity_declaration_returns_input_error(tmp_path: Path, capsys) -> None:
    code = cli.main(["check", str(tmp_path / "missing.toml")])

    captured = capsys.readouterr()
    assert code == 1
    assert "No such file or directory" in captured.err
