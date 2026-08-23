# Identitybook

Identitybook is a small offline CLI for turning **human-declared** visual identity decisions
into a readable guide plus safe CSS and JSON token files. It is useful when an artist, label,
or release system needs a stable written vocabulary for colors, type roles, and recurring
visual motifs before building cover art, layouts, release pages, or design variations.

It has no built-in brand colors, typefaces, platform rules, or trend assumptions. You provide
every token, role, usage note, and review state. Identitybook validates the declaration shape
and produces documents; it does not decide whether the identity works.

## What it checks and generates

- required title, project, narrative, and declaration-basis fields
- ordered, case-insensitively unique lowercase kebab-case IDs for colors, type roles, and motifs
- six-digit `#RRGGBB` color values, normalized to uppercase
- nonempty safe font-family fallback lists; values are restricted so generated CSS cannot carry
  arbitrary declarations
- explicit `draft` or `locked` state for every declared component
- a `DECLARED` state only when every color, type role, and motif is human-marked `locked`
- `IDENTITY_GUIDE.md`, `identity-tokens.css`, `identity-tokens.json`, and a SHA-256 manifest

The generated CSS contains only custom properties for your declared colors and quoted
font-family fallback lists. It does not import, download, install, embed, or confirm fonts.

## What it does not validate

Identitybook does not inspect or validate a logo, font file, font licence, artwork, image
pixels, palette balance, contrast, accessibility, print production, web implementation,
trademark, rights, audience response, platform presentation, release readiness, or creative
quality. A locked component is a human declaration, not independent evidence.

Use a separate image/palette, grid/layout, font-licensing, accessibility, legal, and
platform-specific workflow whenever those facts matter.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Use

Start from [examples/identitybook-example.toml](examples/identitybook-example.toml). Its
project, narrative, names, colors, typography, motifs, and states are fictional. It does not
represent an actual Hologram People, Lack of Fate, Fate Through, client, release, logo, font,
or artwork system.

```bash
identitybook check examples/identitybook-example.toml
identitybook build examples/identitybook-example.toml --output ./identity-guide
```

`check` writes nothing. `build` writes a new guide/token directory and refuses to overwrite an
existing one. The fictional example intentionally has `draft` components, so both commands
return `2` after a valid incomplete declaration.

| Exit code | Meaning |
| --- | --- |
| `0` | Every declared color, type role, and motif is human-marked `locked`. This is not design, legal, or implementation validation. |
| `2` | The declaration is internally valid but one or more components remain `draft`. |
| `1` | Invalid TOML, invalid token syntax, inaccessible input, or an attempt to overwrite output. |

## Declaration shape

```toml
[identity]
title = "Example visual identity"
project = "Example Artist"
narrative = "Human-declared identity narrative."
requirements_basis = "Written art direction or clearly labelled local proposal."

[[colours]]
position = 1
id = "ink"
role = "Primary background"
hex = "#191817"
usage = "Human-declared intended use."
state = "locked"

[[type_roles]]
position = 1
id = "display"
role = "Display text"
font_families = ["Declared Display", "Arial", "sans-serif"]
usage = "Human-declared intended use."
state = "draft"
```

`[[motifs]]` is optional. If present, each motif needs an ordered ID, label, guidance text, and
state. Color and type-role sections each need at least one entry. IDs are not actual asset,
font, logo, or trademark lookups.

Font-family entries may use letters, digits, spaces, periods, and hyphens. This restriction is
for safe static CSS output, not a font-existence or licensing check.

## Output

`build` creates:

- `IDENTITY_GUIDE.md` — human-readable narrative, component tables, declared states, and scope boundary
- `identity-tokens.css` — safe declared custom properties, ready for manual integration
- `identity-tokens.json` — structured declared component data for a design or web workflow
- `manifest.json` — SHA-256 hashes and byte counts for the three generated content files

The output contains only declared identity text and generated-token data. It has no artwork,
font file, absolute input path, analytics, platform response, or evidence of public use.

## Development

```bash
pytest -q
ruff check .
ruff format --check .
python -m compileall -q src
python -m build
```

Identitybook has no runtime dependencies beyond Python 3.11 or newer. Its tests use fictional
identity declarations only; they do not validate real visual systems, logos, assets, fonts,
licences, rights, audience response, or releases.

---

---

<!-- funnel-footer -->
Part of the Gabriel Tools + Code catalog — [browse all tools, products, repositories, and services](https://gabriel-tools-and-code.notgabriels960914.chatgpt.site/).

Free and open source: [theme-contrast](https://github.com/notgabriels-sys/theme-contrast) (WCAG contrast checking for colour themes) · [htmlshot](https://github.com/notgabriels-sys/htmlshot) (HTML → exact-size PNG/PDF) · [50 dark themes for Claude Code](https://github.com/notgabriels-sys/claude-code-50-dark-themes).

Hologram People soundware and Gabriel audio/product work are linked from the master catalog above.

Mixing and mastering enquiries — [public preview](https://gabriel-mixing-and-mastering-d1dmyt.v2.appdeploy.ai/).
