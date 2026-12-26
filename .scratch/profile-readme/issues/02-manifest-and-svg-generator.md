# Ticket 02: Implement Profile Manifest, Deterministic SVG Generator, and README

Status: resolved
Blocked by: 01

## Goal

Author the `profile.toml` **Profile Manifest**, zero-dependency deterministic generator `scripts/generate.py`, unit tests `tests/test_generate.py`, and generate the committed `README.md` and Rosé Pine Dawn / Moon **Theme Pair** SVGs.

## Scope

- Create `profile.toml` containing the `AttackerIV` handle identity (no subtitle) and the `glossa` work entry (`v0.2.2`, `Rust`, `Wayland / Windows`, `MIT`, inline dual-page vector icon paths adapted from `/home/han/Projects/translator/assets/io.github.attackeriv.glossa.svg`).
- Implement `scripts/generate.py` (Python 3 stdlib only, deterministic byte-for-byte output, `--check` and `--root` flags for testability):
  - Generates `assets/hero-light.svg` (Rosé Pine Dawn) and `assets/hero-dark.svg` (Rosé Pine Moon) at `840×116`, with editorial typography, left spine accent, subtle corner folio marks, and single restrained CSS micro-motion on the right-field ink hairline respecting `prefers-reduced-motion: reduce`.
  - Generates `assets/work-<slug>-light.svg` and `assets/work-<slug>-dark.svg` at `840×144`, completely static, with aligned `x=28` / `x=808` margins, custom emblem support + geometric fallback emblem, single `<text>/<tspan>` metadata row, and right-aligned monospace version pill.
  - Generates `README.md` with `<picture>` **Theme Pair** blocks and independent `<a href>` links per work.
- Add `tests/test_generate.py` covering deterministic output, XML escaping, custom vs fallback emblems, and multi-work scaling (2–4 works).
- Run `python3 scripts/generate.py` to produce `assets/*.svg` and `README.md`.

## Acceptance Criteria

- `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exits 0.
- Running `python3 scripts/generate.py` twice produces zero diff.

## Comments

- Created `profile.toml`, zero-dependency `scripts/generate.py`, `tests/test_generate.py`, `README.md`, and the Rosé Pine Dawn / Moon Theme Pair SVGs (`assets/hero-{light,dark}.svg`, `assets/work-glossa-{light,dark}.svg`).
- Fixed `scripts/verify.py` `load_generator_module` to register the transient module in `sys.modules` during `exec_module` for Python 3.13 `@dataclass` compatibility.
- Evidence: `python3 scripts/generate.py --check` passed; `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exited 0 (12/12 tests OK).
