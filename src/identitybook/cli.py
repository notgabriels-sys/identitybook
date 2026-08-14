"""Command-line interface for local Identitybook guides and token packs."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from identitybook import config, report, service


def build_parser() -> argparse.ArgumentParser:
    """Create explicit local identity-guide commands with no brand-service integrations."""

    parser = argparse.ArgumentParser(
        prog="identitybook",
        description="Build declared visual identity guides and safe CSS/JSON token packs locally.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser(
        "check", help="Validate identity declarations without writing output."
    )
    check.add_argument("spec", type=Path, help="Path to a TOML identity declaration.")

    build = commands.add_parser("build", help="Write a new local identity guide and token pack.")
    build.add_argument("spec", type=Path, help="Path to a TOML identity declaration.")
    build.add_argument(
        "--output", required=True, type=Path, help="New output directory for guide and token files."
    )
    return parser


def print_assessment(spec: config.IdentitySpec, assessment: service.Assessment) -> None:
    """Print human-declared token state without turning it into visual or legal validation."""

    drafts = ", ".join(assessment.unresolved_ids) or "None"
    print(f"Identity guide: {spec.identity.title}")
    print(f"Declared identity state: {assessment.status.upper()}")
    print(f"Draft components: {drafts}")
    print(
        "Identitybook does not inspect or validate a logo, font file, font licence, artwork, "
        "image pixels, contrast, accessibility, print, web implementation, trademark, rights, "
        "audience response, platform presentation, release readiness, or creative quality."
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Check a local declaration or write a separate guide/token bundle for human review."""

    args = build_parser().parse_args(argv)
    try:
        spec = config.load_spec(args.spec)
        assessment = service.assess(spec)
        if args.command == "build":
            bundle = report.write_bundle(spec, assessment, args.output)
            print(f"Wrote local identity guide: {bundle.output_path}")
        print_assessment(spec, assessment)
    except (FileExistsError, FileNotFoundError, OSError, TypeError, ValueError) as error:
        print(f"identitybook: {error}", file=sys.stderr)
        return 1
    return 0 if assessment.status == "declared" else 2


if __name__ == "__main__":
    raise SystemExit(main())
