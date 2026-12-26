#!/usr/bin/env python3
"""Deterministic, zero-dependency generator for the AttackerIV Profile README."""

from __future__ import annotations

import argparse
import sys
import textwrap
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

CANVAS_WIDTH = 840
HERO_HEIGHT = 100
WORK_HEIGHT = 144

SERIF_STACK = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
SANS_STACK = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO_STACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


@dataclass(frozen=True)
class ThemePalette:
    name: str
    base: str
    surface: str
    overlay: str
    border: str
    border_accent: str
    text: str
    subtle: str
    muted: str
    iris: str
    pine: str
    foam: str
    rose: str
    emblem_primary: str
    emblem_secondary: str
    emblem_secondary_opacity: float
    version_text: str
    lang_dot: str


PALETTES: dict[str, ThemePalette] = {
    # Canonical Rosé Pine Dawn (light, paired with GitHub #ffffff canvas)
    "light": ThemePalette(
        name="light",
        base="#FAF4ED",
        surface="#FFFAF3",
        overlay="#F2E9E1",
        border="#DFDAD9",
        border_accent="#CECACD",
        text="#575279",
        subtle="#797593",
        muted="#9893A5",
        iris="#907AA9",
        pine="#286983",
        foam="#56949F",
        rose="#D7827E",
        emblem_primary="#575279",
        emblem_secondary="#575279",
        emblem_secondary_opacity=0.58,
        version_text="#286983",
        lang_dot="#D7827E",
    ),
    # Canonical Rosé Pine Moon (dark, paired with GitHub #0d1117 canvas)
    "dark": ThemePalette(
        name="dark",
        base="#232136",
        surface="#2A273F",
        overlay="#393552",
        border="#393552",
        border_accent="#44415A",
        text="#E0DEF4",
        subtle="#908CAA",
        muted="#6E6A86",
        iris="#C4A7E7",
        pine="#3E8FB0",
        foam="#9CCFD8",
        rose="#EA9A97",
        emblem_primary="#E0DEF4",
        emblem_secondary="#C4A7E7",
        emblem_secondary_opacity=0.72,
        version_text="#9CCFD8",
        lang_dot="#EA9A97",
    ),
}


def _xml_attr(value: str) -> str:
    return escape(value, {'"': "&quot;", "'": "&apos;"})


def _wrap_summary(text: str, max_chars: int = 84) -> list[str]:
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return [cleaned]
    wrapped = textwrap.wrap(cleaned, width=max_chars, break_long_words=False)
    if len(wrapped) <= 2:
        return wrapped
    second = wrapped[1]
    if len(second) > max_chars - 1:
        second = second[: max_chars - 1].rstrip()
    return [wrapped[0], f"{second}\u2026"]


def render_hero_svg(handle: str, theme: ThemePalette) -> str:
    escaped_handle = escape(handle)
    base_grad_id = f"ink-base-{theme.name}"
    pl_grad_id = f"ink-pulse-l-{theme.name}"
    pr_grad_id = f"ink-pulse-r-{theme.name}"
    clip_l_id = f"ink-clip-l-{theme.name}"
    clip_r_id = f"ink-clip-r-{theme.name}"

    # Calibrate hairline opacity against GitHub #ffffff (light) vs #0d1117 (dark)
    rule_color = theme.muted if theme.name == "light" else theme.border_accent
    rule_mid_opacity = "0.52" if theme.name == "light" else "0.68"

    return "\n".join(
        [
            '<?xml version="1.0" encoding="utf-8"?>',
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'viewBox="0 0 {CANVAS_WIDTH} {HERO_HEIGHT}" '
                f'width="{CANVAS_WIDTH}" height="{HERO_HEIGHT}" '
                f'role="img" aria-label="{_xml_attr(handle)}">'
            ),
            f"  <title>{escaped_handle}</title>",
            "  <defs>",
            f'    <linearGradient id="{base_grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">',
            f'      <stop offset="0%" stop-color="{rule_color}" stop-opacity="0"/>',
            f'      <stop offset="18%" stop-color="{rule_color}" stop-opacity="{rule_mid_opacity}"/>',
            f'      <stop offset="82%" stop-color="{rule_color}" stop-opacity="{rule_mid_opacity}"/>',
            f'      <stop offset="100%" stop-color="{rule_color}" stop-opacity="0"/>',
            "    </linearGradient>",
            f'    <linearGradient id="{pl_grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">',
            f'      <stop offset="0%" stop-color="{theme.foam}" stop-opacity="0"/>',
            f'      <stop offset="55%" stop-color="{theme.iris}" stop-opacity="0.95"/>',
            f'      <stop offset="100%" stop-color="{theme.iris}" stop-opacity="0"/>',
            "    </linearGradient>",
            f'    <linearGradient id="{pr_grad_id}" x1="0%" y1="0%" x2="100%" y2="0%">',
            f'      <stop offset="0%" stop-color="{theme.iris}" stop-opacity="0"/>',
            f'      <stop offset="45%" stop-color="{theme.iris}" stop-opacity="0.95"/>',
            f'      <stop offset="100%" stop-color="{theme.foam}" stop-opacity="0"/>',
            "    </linearGradient>",
            f'    <clipPath id="{clip_l_id}"><rect x="110" y="75" width="304" height="10"/></clipPath>',
            f'    <clipPath id="{clip_r_id}"><rect x="426" y="75" width="304" height="10"/></clipPath>',
            "  </defs>",
            "  <style>",
            "    @keyframes ink-glide-l {",
            "      0%, 10% { transform: translateX(0px); opacity: 0; }",
            "      24% { opacity: 0.92; }",
            "      72% { opacity: 0.35; }",
            "      88%, 100% { transform: translateX(-230px); opacity: 0; }",
            "    }",
            "    @keyframes ink-glide-r {",
            "      0%, 10% { transform: translateX(0px); opacity: 0; }",
            "      24% { opacity: 0.92; }",
            "      72% { opacity: 0.35; }",
            "      88%, 100% { transform: translateX(230px); opacity: 0; }",
            "    }",
            "    @keyframes ink-bead-breath {",
            "      0%, 100% { opacity: 0.65; transform: scale(0.92); }",
            "      20% { opacity: 1; transform: scale(1.18); }",
            "      45% { opacity: 0.72; transform: scale(1); }",
            "    }",
            "    .ink-pulse-l { animation: ink-glide-l 8.5s cubic-bezier(0.25, 0.1, 0.25, 1) infinite; }",
            "    .ink-pulse-r { animation: ink-glide-r 8.5s cubic-bezier(0.25, 0.1, 0.25, 1) infinite; }",
            "    .ink-bead { transform-origin: 0px 0px; animation: ink-bead-breath 8.5s ease-in-out infinite; }",
            "    @media (prefers-reduced-motion: reduce) {",
            "      .ink-pulse-l, .ink-pulse-r, .ink-bead { animation: none; transform: none; }",
            "      .ink-pulse-l, .ink-pulse-r { opacity: 0; }",
            "      .ink-bead { opacity: 0.8; }",
            "    }",
            "  </style>",
            # Frameless centered Level-1 handle wordmark (zero card box, zero subtitle)
            (
                f'  <text x="420" y="50" text-anchor="middle" fill="{theme.text}" '
                f'font-family="{SERIF_STACK}" font-size="40" font-weight="400" '
                f'letter-spacing="0.06em">{escaped_handle}</text>'
            ),
            # Tapered horizontal divider hairline
            f'  <rect x="110" y="79.5" width="620" height="1" fill="url(#{base_grad_id})"/>',
            # Twin gossamer outward ink pulses
            f'  <g clip-path="url(#{clip_l_id})">',
            f'    <rect class="ink-pulse-l" x="342" y="79" width="72" height="2" rx="1" fill="url(#{pl_grad_id})"/>',
            "  </g>",
            f'  <g clip-path="url(#{clip_r_id})">',
            f'    <rect class="ink-pulse-r" x="426" y="79" width="72" height="2" rx="1" fill="url(#{pr_grad_id})"/>',
            "  </g>",
            # Centered quiet ink bead anchored cleanly at origin (0, 0)
            '  <g transform="translate(420, 80)">',
            f'    <circle class="ink-bead" cx="0" cy="0" r="2.6" fill="{theme.iris}"/>',
            "  </g>",
            "</svg>",
            "",
        ]
    )


def _render_work_emblem(work: dict[str, Any], theme: ThemePalette) -> list[str]:
    tile_x = 28
    tile_y = 34
    tile_size = 76
    tile_stroke = theme.border if theme.name == "light" else theme.border_accent
    lines = [
        (
            f'  <rect x="{tile_x}" y="{tile_y}" width="{tile_size}" '
            f'height="{tile_size}" rx="17" fill="{theme.surface}" '
            f'stroke="{tile_stroke}" stroke-width="1.25"/>'
        )
    ]

    icon_paths = work.get("icon_paths")
    if icon_paths:
        # Scale canonical 64x64 icon coordinate space cleanly into the 72x72 tile
        scale = tile_size / 64.0
        lines.append(f'  <g transform="translate({tile_x}, {tile_y}) scale({scale:.4f})">')
        for idx, item in enumerate(icon_paths):
            path_d = _xml_attr(item["d"])
            if idx == 0:
                fill = theme.emblem_primary
                opacity_val = float(item.get("opacity", 1.0))
            else:
                fill = theme.emblem_secondary
                # Use dark-adapted luminous secondary opacity when using Moon iris tint
                opacity_val = (
                    theme.emblem_secondary_opacity
                    if theme.name == "dark"
                    else float(item.get("opacity", theme.emblem_secondary_opacity))
                )
            opacity_attr = "" if opacity_val >= 0.999 else f' fill-opacity="{opacity_val:.2f}"'
            lines.append(f'    <path fill="{fill}"{opacity_attr} d="{path_d}"/>')
        lines.append("  </g>")
    else:
        monogram = escape(work["name"][0].upper())
        cx = tile_x + tile_size / 2
        cy = tile_y + tile_size / 2 + 10
        lines.append(
            f'  <text x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" '
            f'fill="{theme.emblem_primary}" font-family="{SERIF_STACK}" '
            f'font-size="28" font-weight="400">{monogram}</text>'
        )
    return lines


def render_work_svg(work: dict[str, Any], theme: ThemePalette) -> str:
    name = escape(work["name"])
    repo = escape(work["repo"])
    summary_lines = _wrap_summary(work["summary"])
    aria_label = _xml_attr(f"{work['name']} — {work['summary']}")

    lines: list[str] = [
        '<?xml version="1.0" encoding="utf-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {CANVAS_WIDTH} {WORK_HEIGHT}" '
            f'width="{CANVAS_WIDTH}" height="{WORK_HEIGHT}" '
            f'role="img" aria-label="{aria_label}">'
        ),
        f"  <title>{name} ({repo})</title>",
        # Outer card
        (
            f'  <rect x="0.5" y="0.5" width="{CANVAS_WIDTH - 1}" '
            f'height="{WORK_HEIGHT - 1}" rx="14" '
            f'fill="{theme.base}" stroke="{theme.border}" stroke-width="1"/>'
        ),
    ]

    # Left emblem tile (aligned to x=28)
    lines.extend(_render_work_emblem(work, theme))

    # Row 1: Work title (left) + repo slug & pure-vector arrow (right, aligned to x=808)
    content_x = 126
    right_x = 808
    lines.append(
        f'  <text x="{content_x}" y="44" fill="{theme.text}" '
        f'font-family="{SERIF_STACK}" font-size="23" font-weight="600" '
        f'letter-spacing="0.015em">{name}</text>'
    )
    lines.append(
        f'  <text x="{right_x - 16}" y="41" text-anchor="end" fill="{theme.subtle}" '
        f'font-family="{MONO_STACK}" font-size="12" letter-spacing="0.01em">{repo}</text>'
    )
    lines.append(
        f'  <path d="M{right_x - 8.5} 40.5 L{right_x - 1} 33 M{right_x - 6.5} 33 H{right_x - 1} V38.5" '
        f'fill="none" stroke="{theme.subtle}" stroke-width="1.35" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Row 2: 1-2 line summary description
    if len(summary_lines) == 1:
        lines.append(
            f'  <text x="{content_x}" y="71" fill="{theme.text}" fill-opacity="0.86" '
            f'font-family="{SANS_STACK}" font-size="14" font-weight="400">'
            f"{escape(summary_lines[0])}</text>"
        )
        divider_y = 90
        footer_y = 112
        pill_y = 97.5
    else:
        lines.append(
            f'  <text x="{content_x}" y="68" fill="{theme.text}" fill-opacity="0.86" '
            f'font-family="{SANS_STACK}" font-size="13.5" font-weight="400">'
            f"{escape(summary_lines[0])}</text>"
        )
        lines.append(
            f'  <text x="{content_x}" y="86" fill="{theme.text}" fill-opacity="0.86" '
            f'font-family="{SANS_STACK}" font-size="13.5" font-weight="400">'
            f"{escape(summary_lines[1])}</text>"
        )
        divider_y = 98
        footer_y = 118
        pill_y = 103.5

    # Quiet interior hairline divider
    lines.append(
        f'  <line x1="{content_x}" y1="{divider_y}" x2="{right_x}" y2="{divider_y}" '
        f'stroke="{theme.border}" stroke-width="0.85" stroke-opacity="0.72"/>'
    )

    # Row 3: Left metadata via single <text>+<tspan> flow (collision-proof across OS fonts)
    meta_items: list[str] = [work["language"]]
    if work.get("platforms"):
        meta_items.append(work["platforms"])
    meta_items.append(work["license"])

    dot_cy = footer_y - 4
    lines.append(
        f'  <circle cx="{content_x + 4}" cy="{dot_cy}" r="3.5" fill="{theme.lang_dot}"/>'
    )

    tspans: list[str] = []
    for idx, item in enumerate(meta_items):
        if idx == 0:
            tspans.append(f'<tspan fill="{theme.text}" fill-opacity="0.84">{escape(item)}</tspan>')
        else:
            tspans.append(f'<tspan dx="9" fill="{theme.muted}">\u00b7</tspan>')
            tspans.append(f'<tspan dx="9" fill="{theme.subtle}">{escape(item)}</tspan>')

    lines.append(
        f'  <text x="{content_x + 15}" y="{footer_y}" '
        f'font-family="{MONO_STACK}" font-size="12">{"".join(tspans)}</text>'
    )

    # Right-aligned quiet monospace release version pill (flush to x=808)
    version = work.get("version")
    if version:
        pill_h = 21
        pill_w = max(56, int(len(version) * 7.6 + 22))
        pill_x = right_x - pill_w
        pill_cx = pill_x + pill_w / 2.0
        pill_text_y = footer_y
        lines.append(
            f'  <rect x="{pill_x}" y="{pill_y}" width="{pill_w}" height="{pill_h}" '
            f'rx="6" fill="{theme.overlay}" stroke="{theme.border_accent}" stroke-width="0.9"/>'
        )
        lines.append(
            f'  <text x="{pill_cx:.1f}" y="{pill_text_y}" text-anchor="middle" '
            f'fill="{theme.version_text}" font-family="{MONO_STACK}" '
            f'font-size="11.5" font-weight="500">{escape(version)}</text>'
        )

    lines.append("</svg>")
    lines.append("")
    return "\n".join(lines)


def render_readme(manifest: dict[str, Any]) -> str:
    handle = _xml_attr(manifest["profile"]["handle"])
    blocks: list[str] = [
        "\n".join(
            [
                '<p align="center">',
                "  <picture>",
                '    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />',
                '    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />',
                f'    <img alt="{handle}" src="./assets/hero-light.svg" width="100%" />',
                "  </picture>",
                "</p>",
            ]
        )
    ]

    for work in manifest["works"]:
        slug = work["slug"]
        url = _xml_attr(work["url"])
        alt = _xml_attr(f"{work['name']} — {work['summary']}")
        blocks.append(
            "\n".join(
                [
                    '<p align="center">',
                    f'  <a href="{url}">',
                    "    <picture>",
                    f'      <source media="(prefers-color-scheme: dark)" srcset="./assets/work-{slug}-dark.svg" />',
                    f'      <source media="(prefers-color-scheme: light)" srcset="./assets/work-{slug}-light.svg" />',
                    f'      <img alt="{alt}" src="./assets/work-{slug}-light.svg" width="100%" />',
                    "    </picture>",
                    "  </a>",
                    "</p>",
                ]
            )
        )

    return "\n\n".join(blocks) + "\n"


def render_all(manifest: dict[str, Any]) -> dict[str, str]:
    handle = manifest["profile"]["handle"]
    outputs: dict[str, str] = {
        "assets/hero-light.svg": render_hero_svg(handle, PALETTES["light"]),
        "assets/hero-dark.svg": render_hero_svg(handle, PALETTES["dark"]),
    }
    for work in manifest["works"]:
        slug = work["slug"]
        outputs[f"assets/work-{slug}-light.svg"] = render_work_svg(work, PALETTES["light"])
        outputs[f"assets/work-{slug}-dark.svg"] = render_work_svg(work, PALETTES["dark"])
    outputs["README.md"] = render_readme(manifest)
    return outputs


def write_all(root: Path, manifest: dict[str, Any]) -> list[str]:
    outputs = render_all(manifest)
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    expected_asset_names = {
        Path(rel).name for rel in outputs if Path(rel).parent == Path("assets")
    }
    for existing in sorted(assets_dir.iterdir()):
        if existing.is_file() and existing.name not in expected_asset_names:
            existing.unlink()

    written: list[str] = []
    for rel_path, content in sorted(outputs.items()):
        target = root / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        written.append(rel_path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate AttackerIV Profile README assets.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root containing profile.toml.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that committed outputs match deterministic generation without writing.",
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    manifest_path = root / "profile.toml"
    if not manifest_path.is_file():
        print(f"ERROR: missing manifest {manifest_path}", file=sys.stderr)
        return 1

    manifest = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
    if args.check:
        outputs = render_all(manifest)
        drifted = [
            rel
            for rel, expected in sorted(outputs.items())
            if not (root / rel).is_file() or (root / rel).read_text(encoding="utf-8") != expected
        ]
        if drifted:
            print(f"DRIFT DETECTED: {', '.join(drifted)}", file=sys.stderr)
            return 1
        print("OK: all generated assets are up to date.")
        return 0

    written = write_all(root, manifest)
    print(f"Generated {len(written)} files: {', '.join(written)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
