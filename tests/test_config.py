from pathlib import Path

import pytest

from identitybook import config


def example_spec() -> str:
    return """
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
state = "draft"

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
state = "draft"
""".strip()


def write_spec(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "identitybook.toml"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_ordered_declared_identity_tokens(tmp_path: Path) -> None:
    spec = config.load_spec(write_spec(tmp_path, example_spec()))

    assert spec.identity.title == "Example visual identity"
    assert [colour.id for colour in spec.colours] == ["ink", "signal"]
    assert spec.colours[1].hex == "#A07850"
    assert spec.type_roles[0].font_families == ("Example Display", "Arial", "sans-serif")
    assert spec.motifs[0].id == "grain"


def test_rejects_invalid_colour_and_token_identifiers(tmp_path: Path) -> None:
    invalid_hex = example_spec().replace('hex = "#191817"', 'hex = "#BAD"')
    invalid_id = example_spec().replace('id = "ink"', 'id = "Ink Tone"', 1)

    with pytest.raises(ValueError, match="colour.hex must be a six-digit hexadecimal colour"):
        config.load_spec(write_spec(tmp_path, invalid_hex))
    with pytest.raises(ValueError, match="colour.id must be a lowercase kebab-case identifier"):
        config.load_spec(write_spec(tmp_path, invalid_id))


def test_rejects_unsafe_font_family_and_duplicate_positions(tmp_path: Path) -> None:
    unsafe_font = example_spec().replace('"Arial"', '"Arial; color: red"')
    duplicate_position = example_spec().replace("position = 2", "position = 1", 1)

    with pytest.raises(
        ValueError, match="font family names may contain only letters, digits, spaces"
    ):
        config.load_spec(write_spec(tmp_path, unsafe_font))
    with pytest.raises(ValueError, match="colour positions must be contiguous"):
        config.load_spec(write_spec(tmp_path, duplicate_position))


def test_requires_locked_or_draft_component_states(tmp_path: Path) -> None:
    content = example_spec().replace('state = "draft"', 'state = "approved"', 1)

    with pytest.raises(ValueError, match="component state must be draft or locked"):
        config.load_spec(write_spec(tmp_path, content))
