# Ticket 04: Adopt Frameless Level-1 D1 Ink-Ripple Masthead

Status: resolved
Blocked by: 03

## Goal

Fold the validated UI prototype decision into production: separate Level-1 identity (`AttackerIV`) from Level-2 clickable **Work Card**s by making the **Hero Banner** frameless and centered, moving the single restrained pure-CSS micro-motion onto the tapered divider line between them (Prototype `D1 · Ink Ripple`).

## Prototype Verdict

- Explored 15 throwaway variants across 4 focused UI prototype rounds (archived on local throwaway branch `prototype/profile-readme-exploration`, out of `main`):
  1. Multi-module layout exploration (`prototype-profile.html`: A–D) confirmed the restrained 2-tier architecture (Hero + Work Card) feels cleaner than extra workbench/ambient widgets.
  2. Frameless Level-1 masthead exploration (`prototype-masthead.html`: M1–M4) validated lifting `AttackerIV` out of the duplicate rounded card box so projects exclusively own Rosé Pine paper cards.
  3. Behind-type & seal motion exploration (`prototype-m2.html`: M2a–M2d) showed background/crowned graphic emblems compete with pure typography.
  4. Living-divider explorations (`prototype-divider.html`: D1–D4 & `prototype-d1-ink.html`: D1a–D1c) settled on **`D1 · Ink Ripple`** — centered serif `AttackerIV` over a tapered hairline with a quiet center ink bead sending twin gossamer light pulses outward every `8.5s`.

## Scope

- Update `scripts/generate.py` (`HERO_HEIGHT = 100` and `render_hero_svg`) to emit the frameless Dawn/Moon `D1 · Ink Ripple` **Hero Banner** while keeping the polished baseline **Work Card** intact.
- Update `.scratch/profile-readme/spec.md` and `tests/test_generate.py`.
- Regenerate `assets/*.svg` and `README.md`.
- Re-run 2x `inkscape` + `magick` + `bloodshot sheet` visual QA in both GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`).
- Archive the throwaway `prototype-*.html` files to local branch `prototype/profile-readme-exploration` and remove them from `main`'s working tree.

## Acceptance Criteria

- `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exits 0.
- 2x raster visual QA confirms crisp centered `AttackerIV`, balanced hairline visibility on both `#ffffff` and `#0d1117`, and clean Level-1 / Level-2 visual hierarchy.
- Throwaway `prototype-*.html` files are preserved on `prototype/profile-readme-exploration` and absent from `main`.

## Comments

- Folded winning `D1 · Ink Ripple` frameless Level-1 masthead (`840×100`, centered serif `AttackerIV`, tapered divider hairline calibrated for GitHub `#ffffff` and `#0d1117`, centered ink bead + twin 8.5s outward gossamer pulses with `prefers-reduced-motion: reduce`) into `scripts/generate.py`, updated `.scratch/profile-readme/spec.md` and `tests/test_generate.py`, and regenerated `assets/*.svg` + `README.md`.
- Visual QA: rasterized 2x previews via `inkscape` + `magick` + `bloodshot sheet` on `#ffffff` (Rosé Pine Dawn) and `#0d1117` (Rosé Pine Moon); inspected both high-resolution PNGs and confirmed clean Level-1 / Level-2 hierarchy, crisp centering, and balanced hairline contrast.
- Prototype archival: archived all 5 throwaway `prototype-*.html` explorations as primary source on local branch `prototype/profile-readme-exploration` (`0b59956`) and removed them from `main`.
- Evidence: `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exited 0 (12/12 tests OK).
