"""TOML parsing for declared visual identity tokens and guide components."""

from __future__ import annotations

import re
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import TypeVar

VALID_STATES = {"draft", "locked"}
IDENTIFIER_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FONT_FAMILY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .-]*$")
T = TypeVar("T")


@dataclass(frozen=True)
class Identity:
    """Human-authored identity context without a claim of brand or audience validation."""

    title: str
    project: str
    narrative: str
    requirements_basis: str


@dataclass(frozen=True)
class Colour:
    """A declared semantic colour token and intended usage description."""

    position: int
    id: str
    role: str
    hex: str
    usage: str
    state: str


@dataclass(frozen=True)
class TypeRole:
    """A declared semantic type-role token with safely renderable fallback families."""

    position: int
    id: str
    role: str
    font_families: tuple[str, ...]
    usage: str
    state: str


@dataclass(frozen=True)
class Motif:
    """A declared visual motif or texture direction without artwork analysis."""

    position: int
    id: str
    label: str
    guidance: str
    state: str


@dataclass(frozen=True)
class IdentitySpec:
    """Validated visual identity declarations without font, logo, artwork, or rights evidence."""

    identity: Identity
    colours: tuple[Colour, ...]
    type_roles: tuple[TypeRole, ...]
    motifs: tuple[Motif, ...]


def required_text(value: object, field: str) -> str:
    """Return trimmed required text after rejecting unrelated TOML value types."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a nonempty string")
    return value.strip()


def positive_integer(value: object, field: str) -> int:
    """Require a positive integer position while rejecting TOML booleans."""

    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field} must be a positive integer")
    return value


def component_state(value: object) -> str:
    """Require one explicit human review state without inferring an identity decision."""

    state = required_text(value, "component.state")
    if state not in VALID_STATES:
        raise ValueError("component state must be draft or locked")
    return state


def token_id(value: object, field: str) -> str:
    """Require a CSS-safe lowercase kebab-case token identifier."""

    identifier = required_text(value, field)
    if not IDENTIFIER_RE.fullmatch(identifier):
        raise ValueError(f"{field} must be a lowercase kebab-case identifier")
    return identifier


def hex_colour(value: object) -> str:
    """Validate and normalize a six-digit CSS hex colour without judging contrast or palette."""

    colour = required_text(value, "colour.hex")
    if not HEX_RE.fullmatch(colour):
        raise ValueError("colour.hex must be a six-digit hexadecimal colour")
    return colour.upper()


def font_families(value: object) -> tuple[str, ...]:
    """Parse a safe nonempty fallback list for CSS font-family token output."""

    if not isinstance(value, list) or not value:
        raise ValueError("type_role.font_families must be a nonempty list")
    parsed: list[str] = []
    for item in value:
        family = required_text(item, "type_role.font_families item")
        if not FONT_FAMILY_RE.fullmatch(family):
            raise ValueError(
                "font family names may contain only letters, digits, spaces, periods, and hyphens"
            )
        parsed.append(family)
    normalized = [family.casefold() for family in parsed]
    if len(normalized) != len(set(normalized)):
        raise ValueError("type_role.font_families must be unique after case normalization")
    return tuple(parsed)


def ordered_components(
    components: tuple[T, ...], section: str, position: Callable[[T], int]
) -> tuple[T, ...]:
    """Require contiguous declared positions for one stable guide section."""

    if not components:
        raise ValueError(f"at least one [[{section}]] entry is required")
    ordered = tuple(sorted(components, key=position))
    positions = [position(component) for component in ordered]
    if positions != list(range(1, len(ordered) + 1)):
        raise ValueError(f"{section[:-1]} positions must be contiguous starting at 1")
    return ordered


def validate_unique_ids(components: tuple[object, ...], section: str) -> None:
    """Reject case-insensitive IDs that would collide in a generated token pack."""

    ids = [getattr(component, "id").casefold() for component in components]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{section[:-1]} ids must be unique after case normalization")


def raw_array(document: dict[str, object], name: str, required: bool) -> list[object]:
    """Return a TOML array-of-tables or a stable validation error when its shape is wrong."""

    value = document.get(name)
    if value is None and not required:
        return []
    if not isinstance(value, list):
        raise ValueError(
            f"[[{name}]] entries are required" if required else f"[[{name}]] must be a list"
        )
    return value


def load_spec(path: Path) -> IdentitySpec:
    """Load declared tokens without inspecting any font, logo, artwork, or live brand surface."""

    with path.open("rb") as stream:
        document = tomllib.load(stream)

    raw_identity = document.get("identity")
    if not isinstance(raw_identity, dict):
        raise ValueError("[identity] table is required")
    identity = Identity(
        title=required_text(raw_identity.get("title"), "identity.title"),
        project=required_text(raw_identity.get("project"), "identity.project"),
        narrative=required_text(raw_identity.get("narrative"), "identity.narrative"),
        requirements_basis=required_text(
            raw_identity.get("requirements_basis"), "identity.requirements_basis"
        ),
    )

    colours: list[Colour] = []
    for raw in raw_array(document, "colours", required=True):
        if not isinstance(raw, dict):
            raise ValueError("each [[colours]] entry must be a TOML table")
        colours.append(
            Colour(
                position=positive_integer(raw.get("position"), "colour.position"),
                id=token_id(raw.get("id"), "colour.id"),
                role=required_text(raw.get("role"), "colour.role"),
                hex=hex_colour(raw.get("hex")),
                usage=required_text(raw.get("usage"), "colour.usage"),
                state=component_state(raw.get("state")),
            )
        )

    type_roles: list[TypeRole] = []
    for raw in raw_array(document, "type_roles", required=True):
        if not isinstance(raw, dict):
            raise ValueError("each [[type_roles]] entry must be a TOML table")
        type_roles.append(
            TypeRole(
                position=positive_integer(raw.get("position"), "type_role.position"),
                id=token_id(raw.get("id"), "type_role.id"),
                role=required_text(raw.get("role"), "type_role.role"),
                font_families=font_families(raw.get("font_families")),
                usage=required_text(raw.get("usage"), "type_role.usage"),
                state=component_state(raw.get("state")),
            )
        )

    motifs: list[Motif] = []
    for raw in raw_array(document, "motifs", required=False):
        if not isinstance(raw, dict):
            raise ValueError("each [[motifs]] entry must be a TOML table")
        motifs.append(
            Motif(
                position=positive_integer(raw.get("position"), "motif.position"),
                id=token_id(raw.get("id"), "motif.id"),
                label=required_text(raw.get("label"), "motif.label"),
                guidance=required_text(raw.get("guidance"), "motif.guidance"),
                state=component_state(raw.get("state")),
            )
        )

    colour_items = tuple(colours)
    type_items = tuple(type_roles)
    motif_items = tuple(motifs)
    validate_unique_ids(colour_items, "colours")
    validate_unique_ids(type_items, "type_roles")
    validate_unique_ids(motif_items, "motifs")
    return IdentitySpec(
        identity=identity,
        colours=ordered_components(colour_items, "colours", lambda item: item.position),
        type_roles=ordered_components(type_items, "type_roles", lambda item: item.position),
        motifs=()
        if not motif_items
        else ordered_components(motif_items, "motifs", lambda item: item.position),
    )
