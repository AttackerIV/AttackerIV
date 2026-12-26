"""Unit tests for the deterministic Profile README generator (scripts/generate.py)."""

from __future__ import annotations

import sys
import tempfile
import tomllib
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate  # noqa: E402
import verify  # noqa: E402


class GeneratorTests(unittest.TestCase):
    def test_repo_manifest_renders_deterministically(self) -> None:
        manifest = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
        first = generate.render_all(manifest)
        second = generate.render_all(manifest)
        self.assertEqual(first, second)
        self.assertEqual(
            set(first.keys()),
            {
                "assets/hero-light.svg",
                "assets/hero-dark.svg",
                "assets/work-glossa-light.svg",
                "assets/work-glossa-dark.svg",
                "README.md",
            },
        )

    def test_hero_is_frameless_centered_and_respects_reduced_motion(self) -> None:
        hero_light = generate.render_hero_svg("AttackerIV", generate.PALETTES["light"])
        hero_dark = generate.render_hero_svg("AttackerIV", generate.PALETTES["dark"])
        for svg in (hero_light, hero_dark):
            root = ET.fromstring(svg)
            texts = [
                el.text.strip()
                for el in root.iter()
                if el.tag.endswith("}text") and el.text and el.text.strip()
            ]
            self.assertEqual(texts, ["AttackerIV"])
            self.assertIn('text-anchor="middle"', svg)
            self.assertNotIn('rx="14"', svg)
            self.assertIn("prefers-reduced-motion: reduce", svg)
            self.assertIn("animation: none", svg)
        # Dawn ink & iris on light; Moon ink & iris on dark
        self.assertIn("#575279", hero_light)
        self.assertIn("#907AA9", hero_light)
        self.assertIn("#E0DEF4", hero_dark)
        self.assertIn("#C4A7E7", hero_dark)

    def test_work_card_scales_to_multiple_works_and_fallback_emblem(self) -> None:
        manifest = {
            "profile": {"handle": "AttackerIV"},
            "works": [
                {
                    "slug": "alpha",
                    "name": "alpha",
                    "repo": "AttackerIV/alpha",
                    "url": "https://github.com/AttackerIV/alpha",
                    "summary": "A concise CLI utility with special chars <a & b>.",
                    "language": "Rust",
                    "license": "MIT",
                    "version": "v1.0.0",
                },
                {
                    "slug": "beta-tool",
                    "name": "beta-tool",
                    "repo": "AttackerIV/beta-tool",
                    "url": "https://github.com/AttackerIV/beta-tool",
                    "summary": (
                        "A longer description designed to verify clean two-line wrapping "
                        "without overflowing the 840px card column across desktop renderers."
                    ),
                    "language": "Python",
                    "platforms": "Linux / macOS",
                    "license": "Apache-2.0",
                },
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "generate.py").write_text(
                (ROOT / "scripts" / "generate.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # Write TOML manifest
            toml_lines = ['[profile]\nhandle = "AttackerIV"\n']
            for w in manifest["works"]:
                toml_lines.append("[[works]]")
                for k, v in w.items():
                    toml_lines.append(f'{k} = "{v}"')
                toml_lines.append("")
            (root / "profile.toml").write_text("\n".join(toml_lines), encoding="utf-8")

            generate.write_all(root, manifest)
            self.assertEqual(verify.verify_repo(root), [])

            # Verify fallback monogram and XML escaping
            alpha_svg = (root / "assets" / "work-alpha-light.svg").read_text(encoding="utf-8")
            self.assertIn("&lt;a &amp; b&gt;", alpha_svg)
            self.assertIn(">A</text>", alpha_svg)

            # Verify two-line summary wrap on beta-tool
            beta_svg = (root / "assets" / "work-beta-tool-dark.svg").read_text(encoding="utf-8")
            self.assertIn('y="68"', beta_svg)
            self.assertIn('y="86"', beta_svg)
            self.assertIn("#232136", beta_svg)

    def test_write_all_removes_stale_orphaned_assets(self) -> None:
        manifest = tomllib.loads((ROOT / "profile.toml").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "assets").mkdir()
            stale = root / "assets" / "work-old-light.svg"
            stale.write_text("<svg/>", encoding="utf-8")
            generate.write_all(root, manifest)
            self.assertFalse(stale.exists())


if __name__ == "__main__":
    unittest.main()
