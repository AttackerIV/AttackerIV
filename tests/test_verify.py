"""Unit tests for the fail-closed acceptance verifier (scripts/verify.py)."""

from __future__ import annotations

import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify  # noqa: E402

MINIMAL_HERO_SVG = textwrap.dedent(
    """\
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 116" width="840" height="116">
      <style>
        @keyframes pulse { 0%, 100% { opacity: 0.2; } 50% { opacity: 0.5; } }
        .glint { animation: pulse 9s ease-in-out infinite; }
        @media (prefers-reduced-motion: reduce) {
          .glint { animation: none; opacity: 0.35; }
        }
      </style>
      <rect width="840" height="116" rx="14" fill="#FAF4ED" />
      <text x="52" y="69">AttackerIV</text>
      <line class="glint" x1="260" y1="58" x2="808" y2="58" stroke="#907AA9" />
    </svg>
    """
)

MINIMAL_WORK_SVG = textwrap.dedent(
    """\
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 144" width="840" height="144">
      <rect width="840" height="144" rx="14" fill="#FAF4ED" />
      <text x="120" y="52">demo</text>
      <text x="120" y="80">Small desktop utility</text>
    </svg>
    """
)

MINIMAL_README = textwrap.dedent(
    """\
    <p align="center">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
        <img alt="AttackerIV" src="./assets/hero-light.svg" width="100%" />
      </picture>
    </p>

    <p align="center">
      <a href="https://github.com/AttackerIV/demo">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="./assets/work-demo-dark.svg" />
          <source media="(prefers-color-scheme: light)" srcset="./assets/work-demo-light.svg" />
          <img alt="demo — Small desktop utility" src="./assets/work-demo-light.svg" width="100%" />
        </picture>
      </a>
    </p>
    """
)

STUB_GENERATOR = textwrap.dedent(
    f"""\
    HERO = {MINIMAL_HERO_SVG!r}
    WORK = {MINIMAL_WORK_SVG!r}
    README = {MINIMAL_README!r}

    def render_all(manifest):
        return {{
            "assets/hero-light.svg": HERO,
            "assets/hero-dark.svg": HERO,
            "assets/work-demo-light.svg": WORK,
            "assets/work-demo-dark.svg": WORK,
            "README.md": README,
        }}
    """
)

VALID_MANIFEST = textwrap.dedent(
    """\
    [profile]
    handle = "AttackerIV"

    [[works]]
    slug = "demo"
    name = "demo"
    repo = "AttackerIV/demo"
    url = "https://github.com/AttackerIV/demo"
    summary = "Small desktop utility"
    language = "Rust"
    platforms = "Linux"
    license = "MIT"
    version = "v0.1.0"
    """
)


def _create_valid_fixture(base: Path) -> None:
    (base / "scripts").mkdir(parents=True)
    (base / "assets").mkdir(parents=True)
    (base / "profile.toml").write_text(VALID_MANIFEST, encoding="utf-8")
    (base / "scripts" / "generate.py").write_text(STUB_GENERATOR, encoding="utf-8")
    (base / "README.md").write_text(MINIMAL_README, encoding="utf-8")
    (base / "assets" / "hero-light.svg").write_text(MINIMAL_HERO_SVG, encoding="utf-8")
    (base / "assets" / "hero-dark.svg").write_text(MINIMAL_HERO_SVG, encoding="utf-8")
    (base / "assets" / "work-demo-light.svg").write_text(MINIMAL_WORK_SVG, encoding="utf-8")
    (base / "assets" / "work-demo-dark.svg").write_text(MINIMAL_WORK_SVG, encoding="utf-8")


class VerifyHarnessTests(unittest.TestCase):
    def test_empty_directory_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            errors = verify.verify_repo(Path(tmp))
            self.assertTrue(errors)
            self.assertTrue(any("profile.toml" in err for err in errors))

    def test_valid_fixture_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_fixture(root)
            self.assertEqual(verify.verify_repo(root), [])

    def test_detects_drift_in_committed_svg(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_fixture(root)
            (root / "assets" / "hero-light.svg").write_text(
                MINIMAL_HERO_SVG + "\n<!-- drift -->\n", encoding="utf-8"
            )
            errors = verify.verify_repo(root)
            self.assertTrue(any("drift detected" in err for err in errors))

    def test_detects_orphaned_svg_asset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_fixture(root)
            (root / "assets" / "work-stale-light.svg").write_text(MINIMAL_WORK_SVG, encoding="utf-8")
            errors = verify.verify_repo(root)
            self.assertTrue(any("orphaned" in err for err in errors))

    def test_rejects_privacy_boundary_violations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_fixture(root)
            # Disallowed extra key in [profile]
            bad_manifest = VALID_MANIFEST.replace(
                'handle = "AttackerIV"',
                'handle = "AttackerIV"\nemail = "a@example.com"',
            )
            (root / "profile.toml").write_text(bad_manifest, encoding="utf-8")
            errors = verify.verify_repo(root)
            self.assertTrue(any("Privacy Boundary" in err for err in errors))

    def test_rejects_animated_work_card(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "work-demo-light.svg"
            svg_path.write_text(MINIMAL_HERO_SVG, encoding="utf-8")
            errors = verify.check_svg_file(svg_path, is_hero=False)
            self.assertTrue(any("completely static" in err for err in errors))

    def test_rejects_hero_animation_without_reduced_motion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "hero-light.svg"
            no_rm = MINIMAL_HERO_SVG.replace("prefers-reduced-motion: reduce", "max-width: 1px")
            svg_path.write_text(no_rm, encoding="utf-8")
            errors = verify.check_svg_file(svg_path, is_hero=True)
            self.assertTrue(any("prefers-reduced-motion" in err for err in errors))

    def test_rejects_external_urls_and_stats_in_readme(self) -> None:
        bad_readme = MINIMAL_README + '\n<img src="https://github-readme-stats.vercel.app/api?username=AttackerIV" alt="Stars" />\n'
        errors = verify.check_readme(
            bad_readme,
            {"works": [{"slug": "demo", "url": "https://github.com/AttackerIV/demo"}]},
        )
        self.assertTrue(any("remote image URLs" in err for err in errors))
        self.assertTrue(any("github-readme-stats" in err for err in errors))
        self.assertTrue(any("Stars" in err for err in errors))


if __name__ == "__main__":
    unittest.main()
