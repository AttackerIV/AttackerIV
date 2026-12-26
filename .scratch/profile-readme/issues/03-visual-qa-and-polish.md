# Ticket 03: Visual Raster QA and Polish

Status: resolved
Blocked by: 02

## Goal

Rasterize all generated **Theme Pair** SVGs in simulated GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`) contexts using local `inkscape` and `magick` / `bloodshot`, inspect rendered visual alignment, typography, contrast, and spacing, and apply any needed visual polish.

## Scope

- Rasterize `assets/hero-{light,dark}.svg` and `assets/work-glossa-{light,dark}.svg` at 2x resolution via `inkscape`.
- Composite realistic simulated GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`) stacked profile previews and a labeled contact sheet under `.scratch/profile-readme/qa/` (gitignored).
- Visually inspect the rendered PNGs directly and verify:
  - Text clipping, overlap, baseline alignment, and right-margin alignment (`x=808`).
  - Icon proportions and light/dark legibility for `glossa`'s dual-page mark.
  - Contrast and visual balance on both `#ffffff` (Dawn) and `#0d1117` (Moon).
- Refine generator layout/tokens if any visual defect is found, regenerate assets, and re-verify.

## Acceptance Criteria

- Visual inspection confirms crisp typography, zero clipping/overlap, harmonious Dawn/Moon contrast on GitHub backgrounds, and balanced 2-module composition.
- `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exits 0 after final polish.

## Comments

- Rasterized all four Theme Pair SVGs at 2x (`1680px`) via `inkscape` and composited simulated GitHub Light (`#ffffff`) and GitHub Dark (`#0d1117`) profile stacks via `magick` plus a labeled comparison sheet via `bloodshot sheet` under `.scratch/profile-readme/qa/` (gitignored).
- Visual polish pass after inspecting initial 2x renders:
  - Removed 90° corner L-brackets from Hero Banner so its `rx=14` silhouette matches the Work Card cohesively.
  - Tightened Hero horizontal hairline gap (`x=312` -> `x=278`), spine height (`48px` -> `40px`), and baseline (`y=69` -> `y=68`) for cleaner optical centering.
  - Re-centered Work Card right column vertically (`+6px` upward shift, `76x76` emblem tile at `y=34..110`, softer `#DFDAD9` light tile stroke, aligned `↗` vector arrow, `21px`-tall version pill) so both columns share optical center `y=72`.
- Re-rasterized and re-inspected both 2x previews: crisp typography, zero clipping/overlap, balanced Dawn/Moon contrast on `#ffffff` and `#0d1117`.
- Evidence: `python3 scripts/verify.py && python3 -m unittest discover -s tests -v` exited 0 (12/12 tests OK) after final polish.
