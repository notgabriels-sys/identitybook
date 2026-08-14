"""Declared Identitybook guide, CSS-token, and JSON-token renderers."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from identitybook.config import IdentitySpec
from identitybook.service import Assessment


@dataclass(frozen=True)
class TokenBundle:
    """Files written by one non-overwriting local visual-identity token build."""

    output_path: Path
    files: tuple[Path, ...]
    manifest_path: Path


def markdown_cell(value: object) -> str:
    """Keep declared values inside one predictable Markdown table cell."""

    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def unresolved_text(ids: tuple[str, ...]) -> str:
    """Render declared draft components in a compact stable guide heading."""

    return ", ".join(f"`{identifier}`" for identifier in ids) or "None"


def render_markdown(spec: IdentitySpec, assessment: Assessment) -> str:
    """Render authored identity declarations without visual, legal, or audience evaluation."""

    lines = [
        f"# {spec.identity.title}",
        "",
        f"**Project (declared):** {spec.identity.project}  ",
        f"**Declared identity state:** {assessment.status.upper()}  ",
        f"**Draft components:** {unresolved_text(assessment.unresolved_ids)}",
        "",
        "## Narrative",
        "",
        spec.identity.narrative,
        "",
        "## Declared colour system",
        "",
        "| # | ID | Role | Hex | Usage | State |",
        "| ---: | --- | --- | --- | --- | --- |",
    ]
    for colour in spec.colours:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(colour.position),
                    f"`{colour.id}`",
                    markdown_cell(colour.role),
                    f"`{colour.hex}`",
                    markdown_cell(colour.usage),
                    colour.state,
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Declared typography roles",
            "",
            "| # | ID | Role | Font-family fallback order | Usage | State |",
            "| ---: | --- | --- | --- | --- | --- |",
        ]
    )
    for type_role in spec.type_roles:
        lines.append(
            "| "
            + " | ".join(
                [
                    str(type_role.position),
                    f"`{type_role.id}`",
                    markdown_cell(type_role.role),
                    markdown_cell(" → ".join(type_role.font_families)),
                    markdown_cell(type_role.usage),
                    type_role.state,
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Declared motifs",
            "",
            "| # | ID | Label | Guidance | State |",
            "| ---: | --- | --- | --- | --- |",
        ]
    )
    if spec.motifs:
        for motif in spec.motifs:
            lines.append(
                "| "
                + " | ".join(
                    [
                        str(motif.position),
                        f"`{motif.id}`",
                        markdown_cell(motif.label),
                        markdown_cell(motif.guidance),
                        motif.state,
                    ]
                )
                + " |"
            )
    else:
        lines.append("| — | — | No motifs declared | — | — |")
    lines.extend(
        [
            "",
            "## Declaration basis",
            "",
            spec.identity.requirements_basis,
            "",
            "## Scope boundary",
            "",
            (
                "Identitybook renders human-declared visual identity tokens and guide text. "
                "It does not inspect or validate a logo, font file, font licence, artwork, "
                "or image pixels, contrast, accessibility, print, web implementation, "
                "trademark, rights, audience response, platform presentation, release readiness, "
                "or creative quality. A locked "
                "component is a human declaration, not independent evidence."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def css_font_families(families: tuple[str, ...]) -> str:
    """Render validated safe family names as quoted CSS fallback values."""

    return ", ".join(f'"{family}"' for family in families)


def render_css(spec: IdentitySpec) -> str:
    """Render only safe declared CSS custom properties without importing fonts or assets."""

    lines = [
        "/*",
        " * Identitybook declared tokens only.",
        " * No font availability, licence, contrast, accessibility, or implementation validation.",
        " */",
        ":root {",
    ]
    lines.extend(f"  --identity-colour-{colour.id}: {colour.hex};" for colour in spec.colours)
    lines.extend(
        f"  --identity-font-{type_role.id}: {css_font_families(type_role.font_families)};"
        for type_role in spec.type_roles
    )
    lines.extend(["}", ""])
    return "\n".join(lines)


def tokens_document(spec: IdentitySpec, assessment: Assessment) -> dict[str, object]:
    """Return structured declared tokens without evaluating visual or legal suitability."""

    return {
        "schema_version": 1,
        "title": spec.identity.title,
        "project": spec.identity.project,
        "narrative": spec.identity.narrative,
        "requirements_basis": spec.identity.requirements_basis,
        "status": assessment.status,
        "unresolved_ids": list(assessment.unresolved_ids),
        "colours": [
            {
                "position": colour.position,
                "id": colour.id,
                "role": colour.role,
                "hex": colour.hex,
                "usage": colour.usage,
                "state": colour.state,
            }
            for colour in spec.colours
        ],
        "type_roles": [
            {
                "position": type_role.position,
                "id": type_role.id,
                "role": type_role.role,
                "font_families": list(type_role.font_families),
                "usage": type_role.usage,
                "state": type_role.state,
            }
            for type_role in spec.type_roles
        ],
        "motifs": [
            {
                "position": motif.position,
                "id": motif.id,
                "label": motif.label,
                "guidance": motif.guidance,
                "state": motif.state,
            }
            for motif in spec.motifs
        ],
    }


def sha256(path: Path) -> str:
    """Return a generated content hash for a portable local token manifest."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_bundle(spec: IdentitySpec, assessment: Assessment, output_path: Path) -> TokenBundle:
    """Write a new local identity-guide token bundle without replacing an existing output."""

    if output_path.exists():
        raise FileExistsError(f"output directory already exists: {output_path}")
    output_path.mkdir(parents=True)

    markdown_path = output_path / "IDENTITY_GUIDE.md"
    css_path = output_path / "identity-tokens.css"
    tokens_path = output_path / "identity-tokens.json"
    markdown_path.write_text(render_markdown(spec, assessment), encoding="utf-8")
    css_path.write_text(render_css(spec), encoding="utf-8")
    tokens_path.write_text(
        json.dumps(tokens_document(spec, assessment), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    files = (markdown_path, css_path, tokens_path)
    manifest_path = output_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "title": spec.identity.title,
                "project": spec.identity.project,
                "status": assessment.status,
                "unresolved_ids": list(assessment.unresolved_ids),
                "files": [
                    {"path": path.name, "bytes": path.stat().st_size, "sha256": sha256(path)}
                    for path in files
                ],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return TokenBundle(output_path=output_path, files=files, manifest_path=manifest_path)
