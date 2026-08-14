import hashlib
import json
from pathlib import Path

import pytest

from identitybook import config, report, service


def example_spec() -> config.IdentitySpec:
    return config.IdentitySpec(
        identity=config.Identity(
            title="Example visual identity",
            project="Example Artist",
            narrative="Fictional identity narrative for local review only.",
            requirements_basis="Fictional art-direction declarations, not a live brand audit.",
        ),
        colours=(
            config.Colour(
                position=1,
                id="ink",
                role="Primary background",
                hex="#191817",
                usage="Fictional base field.",
                state="locked",
            ),
            config.Colour(
                position=2,
                id="signal",
                role="Primary accent",
                hex="#A07850",
                usage="Fictional restrained accent.",
                state="draft",
            ),
        ),
        type_roles=(
            config.TypeRole(
                position=1,
                id="display",
                role="Display text",
                font_families=("Example Display", "Arial", "sans-serif"),
                usage="Fictional title treatment.",
                state="locked",
            ),
        ),
        motifs=(
            config.Motif(
                position=1,
                id="grain",
                label="Fine grain",
                guidance="Fictional texture direction.",
                state="draft",
            ),
        ),
    )


def test_renders_declared_tokens_and_scope_boundary_without_brand_claims() -> None:
    spec = example_spec()
    assessment = service.assess(spec)
    markdown = report.render_markdown(spec, assessment)
    css = report.render_css(spec)

    assert "# Example visual identity" in markdown
    assert "INCOMPLETE" in markdown
    assert "colour:signal" in markdown
    assert "does not inspect or validate a logo" in markdown
    assert "--identity-colour-ink: #191817;" in css
    assert '--identity-font-display: "Example Display", "Arial", "sans-serif";' in css


def test_writes_hashed_token_bundle_without_overwriting(tmp_path: Path) -> None:
    spec = example_spec()
    output = tmp_path / "identity-guide"
    bundle = report.write_bundle(spec, service.assess(spec), output)

    assert {path.name for path in bundle.files} == {
        "IDENTITY_GUIDE.md",
        "identity-tokens.css",
        "identity-tokens.json",
    }
    tokens = json.loads((output / "identity-tokens.json").read_text(encoding="utf-8"))
    assert tokens["status"] == "incomplete"
    assert tokens["colours"][1]["hex"] == "#A07850"
    manifest = json.loads(bundle.manifest_path.read_text(encoding="utf-8"))
    assert (
        manifest["files"][0]["sha256"]
        == hashlib.sha256((output / "IDENTITY_GUIDE.md").read_bytes()).hexdigest()
    )
    assert str(tmp_path) not in bundle.manifest_path.read_text(encoding="utf-8")

    with pytest.raises(FileExistsError, match="output directory already exists"):
        report.write_bundle(spec, service.assess(spec), output)
