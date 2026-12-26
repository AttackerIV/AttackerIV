# Profile README Specification (`AttackerIV/AttackerIV`)

## Overview

Design and build the self-hosted **Profile README** for `AttackerIV`, replacing GitHub's hidden pinned repositories and activity sections under GitHub's private profile mode ("Make profile private and hide activity").

All terminology follows [GLOSSARY.md](../../GLOSSARY.md). Architectural boundaries follow [ADR-0001](../../docs/adr/0001-privacy-first-self-curated-profile.md) and [ADR-0002](../../docs/adr/0002-local-deterministic-self-hosted-svg-generation.md).

## Settled Requirements

### 1. Identity & Privacy Boundary (ADR-0001)
- Handle-only public identity: `AttackerIV`.
- Strictly exclude real name, email addresses, location/timezone, social links, and all personal activity, star, fork, commit, streak, follower, or language-ratio metrics.
- English-only single-file `README.md`.

### 2. Visual System & Theme Pair
- Editorial warm paper & ink aesthetic adapted to viewer color scheme via GitHub-supported `<picture>` elements (`prefers-color-scheme: dark` / `light`).
- **Light Theme — Rosé Pine Dawn** (on GitHub `#ffffff`):
  - Base `#FAF4ED`, Surface `#FFFAF3`, Overlay `#F2E9E1`, Border `#DFDAD9`, Accent Border `#CECACD`
  - Text `#575279`, Subtle `#797593`, Muted `#9893A5`
  - Iris `#907AA9`, Pine `#286983`, Foam `#56949F`, Rose `#D7827E`
- **Dark Theme — Rosé Pine Moon** (on GitHub `#0d1117`):
  - Base `#232136`, Surface `#2A273F`, Overlay `#393552`, Border `#393552`, Accent Border `#44415A`
  - Text `#E0DEF4`, Subtle `#908CAA`, Muted `#6E6A86`
  - Iris `#C4A7E7`, Pine `#3E8FB0`, Foam `#9CCFD8`, Rose `#EA9A97`
- **Typography**: Curated system font stacks only (no external `@import` or remote fonts blocked by GitHub `camo` / `<img>`):
  - Display / Serif: `Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif`
  - Body / Sans: `-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif`
  - Metadata / Mono: `ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace`
- **Motion**: Exactly one restrained pure-CSS micro-motion across the entire **Profile README**, located on a low-contrast geometric detail inside the **Hero Banner** (8–10s gentle cycle), with `@media (prefers-reduced-motion: reduce)` freezing it cleanly. Every **Work Card** is completely static.

### 3. Layout & Modules
- Unified `840px` canvas width across all visual plates (`width="100%"` in `<picture>`), keeping vertical interior margins aligned (`x=28` left, `x=808` right) and zero `##` headings or horizontal rule clutter in `README.md`.
- **Hero Banner** (`assets/hero-light.svg`, `assets/hero-dark.svg`):
  - Canvas: `840×100`, **frameless / transparent background** (directly on GitHub `#ffffff` / `#0d1117`) to separate Level-1 identity cleanly from Level-2 clickable **Work Card**s below.
  - Centered serif `AttackerIV` wordmark (`font-size="40"`, `letter-spacing="0.06em"`), with no subtitle, bio, or slogan sentence.
  - Below the wordmark (`y=80`): a tapered horizontal hairline (`x=110..730`) with a quiet centered ink bead (`x=420`) that sends twin gossamer light pulses softly outward left and right every `8.5s` (the single pure-CSS micro-motion on the page, respecting `@media (prefers-reduced-motion: reduce)`).
- **Work Card** (`assets/work-<slug>-light.svg`, `assets/work-<slug>-dark.svg`):
  - Canvas: `840×144`, `rx="14"`.
  - Pure vector (no screenshots on the profile page).
  - Left emblem (`68×68` rounded tile) supporting custom inline vector paths (for `glossa`, derived from `io.github.attackeriv.glossa.svg` with light/dark color adaptation) and a clean geometric fallback emblem for future works.
  - Content column: title (`glossa`), right-aligned repo handle (`AttackerIV/glossa`) + pure-vector arrow, 1–2 line description (`A marginal gloss for reading: zero-config English-Chinese lookup and translation`), and quiet bottom metadata row (`Rust · Wayland / Windows · MIT` via single `<text>` + `<tspan>` layout to avoid cross-OS overlap, plus right-aligned monospace version pill `v0.2.2`).
  - Whole card wraps in `<a href="https://github.com/AttackerIV/glossa">` in `README.md`.
  - Scales cleanly by stacking additional `840px` cards vertically when 2–4 works are listed in the **Profile Manifest**.

### 4. Generation, Verification & Visual QA (ADR-0002)
- Single source of truth: `profile.toml` (**Profile Manifest**).
- Deterministic zero-dependency generator: `python3 scripts/generate.py` (Python 3.13 stdlib, using `tomllib`), generating all `assets/*.svg` **Theme Pair** files and `README.md`.
- Canonical fail-closed acceptance check command (documented in `AGENTS.md`):
  `python3 scripts/verify.py && python3 -m unittest discover -s tests -v`
  - Validates `profile.toml` schema and required fields.
  - Validates zero drift between `profile.toml` and committed `assets/*.svg` + `README.md` (including no orphaned `assets/*.svg`).
  - Validates XML well-formedness, explicit `viewBox`/`width`/`height`, absence of `<script>`, `@import`, or remote `http(s)` asset loads inside SVGs, presence of `prefers-reduced-motion: reduce` on animated SVGs, and zero animations on **Work Card** SVGs.
  - Validates **Privacy Boundary** rules (no third-party stat hosts, shields badges, mailto/social links, or activity/star/commit telemetry).
  - Validates `<picture>` light/dark pair symmetry and `<a href>` link integrity in `README.md`.
- Development-time visual QA (non-mandatory repo runtime dependency): rasterize light/dark SVGs using local `inkscape` onto simulated GitHub `#ffffff` and `#0d1117` canvases with `magick` / `bloodshot` and visually inspect every card before sign-off.

## Out of Scope
- Creating or pushing the `AttackerIV/AttackerIV` GitHub remote repository (deferred until explicit user sign-off after visual review).
- Automated GitHub Actions workflows or `pixi.toml` runtime dependencies.
