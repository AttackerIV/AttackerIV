# Ticket 01: Establish Acceptance Check Harness and Update AGENTS.md

Status: resolved
Blocked by: none

## Goal

Establish the zero-dependency Python acceptance verification command and document it in `AGENTS.md` before profile asset implementation begins (per `AGENTS.md` Compass rules).

## Scope

- Add `.gitignore` covering Python caches and local raster QA outputs (`.scratch/*/qa/`).
- Implement fail-closed `scripts/verify.py` (Python 3 stdlib only) validating:
  - `profile.toml` presence and schema (`profile`, `works[]`, required keys, valid slug/HTTPS URLs).
  - Deterministic parity between `scripts/generate.py` output and committed `README.md` + `assets/*.svg` (zero drift, zero orphaned SVGs).
  - XML well-formedness and SVG hygiene (`viewBox`, no `<script>`, no `@import`, no external image/font URLs).
  - Motion rules (animated **Hero Banner** declares `@media (prefers-reduced-motion: reduce)`; **Work Card** SVGs contain no `<style>` animations or SMIL tags).
  - **Privacy Boundary** guardrails across `profile.toml`, `README.md`, and `assets/*.svg` (no stat services, shields badges, `mailto:`, social domains, or activity/star/follower/commit metrics).
  - `README.md` `<picture>` light/dark **Theme Pair** completeness and valid asset references.
- Implement `tests/test_verify.py` exercising both valid fixture trees and fail-closed violation cases.
- Document `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` in `AGENTS.md`.

## Acceptance Criteria

- `AGENTS.md` records the exact acceptance check command in `## Compass`.
- `python3 -m unittest discover -s tests -v` passes with all verification tests green.
- `python3 scripts/verify.py` exits non-zero with clear missing-file diagnostics prior to Ticket 02.

## Comments

- Added `.gitignore`, fail-closed `scripts/verify.py`, and `tests/test_verify.py` (Python 3 stdlib only).
- Documented canonical acceptance check `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` in `AGENTS.md`.
- Evidence: `python3 -m unittest discover -s tests -v` passed (8/8 tests OK in 0.006s); `python3 scripts/verify.py` failed closed as expected with missing-file diagnostics prior to Ticket 02.
