"""Declared component-completeness state for local Identitybook guides."""

from __future__ import annotations

from dataclasses import dataclass

from identitybook.config import IdentitySpec


@dataclass(frozen=True)
class Assessment:
    """Human-declared guide state without independent visual, legal, or audience validation."""

    status: str
    unresolved_ids: tuple[str, ...]
    component_count: int


def assess(spec: IdentitySpec) -> Assessment:
    """Expose declared drafts without evaluating system appropriateness."""

    unresolved = [f"colour:{colour.id}" for colour in spec.colours if colour.state != "locked"]
    unresolved.extend(
        f"type_role:{type_role.id}" for type_role in spec.type_roles if type_role.state != "locked"
    )
    unresolved.extend(f"motif:{motif.id}" for motif in spec.motifs if motif.state != "locked")
    component_count = len(spec.colours) + len(spec.type_roles) + len(spec.motifs)
    status = "declared" if not unresolved else "incomplete"
    return Assessment(
        status=status, unresolved_ids=tuple(unresolved), component_count=component_count
    )
