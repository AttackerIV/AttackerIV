#!/usr/bin/env python3
"""Fail-closed acceptance verifier for the AttackerIV Profile README."""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SVG_NS = "http://www.w3.org/2000/svg"
ALLOWED_PROFILE_KEYS = {"handle"}
ALLOWED_WORK_KEYS = {
    "slug",
    "name",
    "repo",
    "url",
    "summary",
    "language",
    "platforms",
    "license",
    "version",
    "icon_paths",
}

FORBIDDEN_HOSTS_OR_PATTERNS = (
    "github-readme-stats",
    "streak-stats",
    "shields.io",
    "badgen.net",
    "komarev",
    "activity-graph",
    "vercel.app",
    "herokuapp.com",
    "wakatime",
    "mailto:",
    "twitter.com",
    "x.com/",
    "linkedin.com",
    "t.me/",
    "instagram.com",
    "bsky.app",
    "mastodon.",
)

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PRIVACY_METRIC_RE = re.compile(
    r"\b(stars?|forks?|followers?|following|commits?|contributions?|streak|sponsors?)\b",
    re.IGNORECASE,
)
HANDLE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]*$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SMIL_TAGS = {"animate", "animateTransform", "animateMotion", "animateColor", "set"}


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def validate_manifest(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["profile.toml root must be a TOML table"]

    profile = data.get("profile")
    if not isinstance(profile, dict):
        errors.append("profile.toml must define a [profile] table")
    else:
        extra_profile = set(profile.keys()) - ALLOWED_PROFILE_KEYS
        if extra_profile:
            errors.append(
                f"[profile] contains disallowed keys (Privacy Boundary): {sorted(extra_profile)}"
            )
        handle = profile.get("handle")
        if not isinstance(handle, str) or not HANDLE_RE.match(handle):
            errors.append("[profile].handle must be a non-empty GitHub handle")

    works = data.get("works")
    if not isinstance(works, list) or not works:
        errors.append("profile.toml must define at least one [[works]] entry")
        return errors

    seen_slugs: set[str] = set()
    for idx, work in enumerate(works, start=1):
        prefix = f"works[{idx}]"
        if not isinstance(work, dict):
            errors.append(f"{prefix} must be a table")
            continue

        extra_keys = set(work.keys()) - ALLOWED_WORK_KEYS
        if extra_keys:
            errors.append(f"{prefix} contains unknown keys: {sorted(extra_keys)}")

        slug = work.get("slug")
        if not isinstance(slug, str) or not SLUG_RE.match(slug):
            errors.append(f"{prefix}.slug must match ^[a-z0-9][a-z0-9-]*$")
        elif slug in seen_slugs:
            errors.append(f"duplicate work slug: {slug}")
        else:
            seen_slugs.add(slug)

        for req_key in ("name", "summary", "language", "license"):
            val = work.get(req_key)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{prefix}.{req_key} must be a non-empty string")

        summary = work.get("summary")
        if isinstance(summary, str) and len(summary) > 140:
            errors.append(f"{prefix}.summary exceeds 140 characters ({len(summary)})")

        repo = work.get("repo")
        url = work.get("url")
        if not isinstance(repo, str) or not REPO_RE.match(repo):
            errors.append(f"{prefix}.repo must be in owner/repo format")
        if not isinstance(url, str) or not url.startswith("https://github.com/"):
            errors.append(f"{prefix}.url must be an https://github.com/ URL")
        elif isinstance(repo, str) and url != f"https://github.com/{repo}":
            errors.append(f"{prefix}.url ({url}) must match https://github.com/{repo}")

        for opt_key in ("platforms", "version"):
            if opt_key in work:
                val = work[opt_key]
                if not isinstance(val, str) or not val.strip():
                    errors.append(f"{prefix}.{opt_key} must be a non-empty string when provided")

        if "icon_paths" in work:
            paths = work["icon_paths"]
            if not isinstance(paths, list) or not paths:
                errors.append(f"{prefix}.icon_paths must be a non-empty list when provided")
            else:
                for p_idx, item in enumerate(paths, start=1):
                    if not isinstance(item, dict) or not isinstance(item.get("d"), str) or not item["d"].strip():
                        errors.append(f"{prefix}.icon_paths[{p_idx}] must include a non-empty path 'd'")
                    if "opacity" in item:
                        op = item["opacity"]
                        if not isinstance(op, (int, float)) or not (0.0 < float(op) <= 1.0):
                            errors.append(f"{prefix}.icon_paths[{p_idx}].opacity must be in (0, 1]")

    return errors


def check_privacy_text(label: str, raw_text: str, visible_text: str) -> list[str]:
    errors: list[str] = []
    lowered = raw_text.lower()
    for token in FORBIDDEN_HOSTS_OR_PATTERNS:
        if token in lowered:
            errors.append(f"{label}: forbidden privacy/external token detected: {token!r}")
    if EMAIL_RE.search(raw_text):
        errors.append(f"{label}: email address detected (violates Privacy Boundary)")
    metric_match = PRIVACY_METRIC_RE.search(visible_text)
    if metric_match:
        errors.append(
            f"{label}: forbidden metric/activity term in visible text: {metric_match.group(0)!r}"
        )
    return errors


def check_svg_file(svg_path: Path, is_hero: bool) -> list[str]:
    errors: list[str] = []
    label = svg_path.name
    raw = svg_path.read_text(encoding="utf-8")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return [f"{label}: invalid XML ({exc})"]

    if root.tag != f"{{{SVG_NS}}}svg":
        errors.append(f"{label}: root element must be <svg> in SVG namespace, got {root.tag}")

    view_box = root.attrib.get("viewBox", "")
    vb_parts = view_box.split()
    if len(vb_parts) != 4 or vb_parts[0] != "0" or vb_parts[1] != "0" or vb_parts[2] != "840":
        errors.append(f"{label}: viewBox must start with '0 0 840 <H>', got {view_box!r}")
    if root.attrib.get("width") != "840" or not root.attrib.get("height"):
        errors.append(f"{label}: explicit width='840' and height attributes are required")

    if "@import" in raw:
        errors.append(f"{label}: external CSS @import is forbidden inside GitHub SVGs")

    # Strip the standard SVG xmlns declaration before checking for remote URLs.
    raw_without_xmlns = raw.replace(f'xmlns="{SVG_NS}"', "").replace(f"xmlns='{SVG_NS}'", "")
    if re.search(r"https?://", raw_without_xmlns, re.IGNORECASE):
        errors.append(f"{label}: external http(s) URL is forbidden inside self-hosted SVGs")

    style_blocks: list[str] = []
    visible_chunks: list[str] = []

    for elem in root.iter():
        lname = _local_name(elem.tag)
        if lname in {"script", "foreignObject", "image"}:
            errors.append(f"{label}: forbidden SVG element <{lname}>")
        if lname in SMIL_TAGS:
            errors.append(f"{label}: SMIL animation element <{lname}> is forbidden")
        for attr in elem.attrib:
            attr_local = _local_name(attr)
            if attr_local.lower().startswith("on"):
                errors.append(f"{label}: inline event handler attribute {attr_local!r} is forbidden")
        if lname == "style" and elem.text:
            style_blocks.append(elem.text)
        if lname in {"text", "tspan", "title", "desc"} and elem.text:
            visible_chunks.append(elem.text)

    combined_css = "\n".join(style_blocks)
    has_css_anim = bool(re.search(r"@keyframes|\banimation\b", combined_css))

    if is_hero:
        if has_css_anim:
            if "prefers-reduced-motion: reduce" not in combined_css:
                errors.append(f"{label}: animated Hero Banner must declare prefers-reduced-motion: reduce")
            if "animation: none" not in combined_css:
                errors.append(f"{label}: prefers-reduced-motion block must disable animation with 'animation: none'")
    else:
        if has_css_anim or style_blocks:
            if has_css_anim:
                errors.append(f"{label}: Work Card SVGs must be completely static (no CSS animation)")

    errors.extend(check_privacy_text(label, raw, " ".join(visible_chunks)))
    return errors


def check_readme(readme_text: str, manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for line in readme_text.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,6}\s", stripped):
            errors.append(f"README.md: markdown heading is disallowed in card layout ({stripped!r})")
        if re.match(r"^[-*_]{3,}$", stripped) or "<hr" in stripped.lower():
            errors.append("README.md: horizontal rules are disallowed in card layout")

    if re.search(r'(?:src|srcset)=["\']https?://', readme_text, re.IGNORECASE):
        errors.append("README.md: remote image URLs are forbidden (must use self-hosted ./assets/*.svg)")

    # Hero Theme Pair checks
    for required_fragment in (
        'media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg"',
        'media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg"',
        'src="./assets/hero-light.svg"',
    ):
        if required_fragment not in readme_text:
            errors.append(f"README.md: missing Hero Theme Pair fragment: {required_fragment}")

    for work in manifest.get("works", []):
        slug = work["slug"]
        url = work["url"]
        for required_fragment in (
            f'href="{url}"',
            f'media="(prefers-color-scheme: dark)" srcset="./assets/work-{slug}-dark.svg"',
            f'media="(prefers-color-scheme: light)" srcset="./assets/work-{slug}-light.svg"',
            f'src="./assets/work-{slug}-light.svg"',
        ):
            if required_fragment not in readme_text:
                errors.append(f"README.md: missing Work Card fragment for {slug!r}: {required_fragment}")

    # Extract alt text and non-tag text for Privacy Boundary metric scan
    alt_texts = re.findall(r'alt="([^"]*)"', readme_text)
    if any(not a.strip() for a in alt_texts):
        errors.append("README.md: every <img> must have non-empty alt text")
    stripped_tags = re.sub(r"<[^>]+>", " ", readme_text)
    visible = " ".join(alt_texts) + " " + stripped_tags
    errors.extend(check_privacy_text("README.md", readme_text, visible))
    return errors


def load_generator_module(generator_path: Path) -> Any:
    module_name = f"_profile_generator_{abs(hash(generator_path.resolve()))}"
    spec = importlib.util.spec_from_file_location(module_name, generator_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"unable to load generator module from {generator_path}")
    module = importlib.util.module_from_spec(spec)
    previous = sys.modules.get(module_name)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        if previous is None:
            sys.modules.pop(module_name, None)
        else:
            sys.modules[module_name] = previous
    if not hasattr(module, "render_all"):
        raise RuntimeError(f"{generator_path} does not expose render_all(manifest)")
    return module


def verify_repo(root: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = root / "profile.toml"
    generator_path = root / "scripts" / "generate.py"
    readme_path = root / "README.md"
    assets_dir = root / "assets"

    for required, kind in (
        (manifest_path, "file"),
        (generator_path, "file"),
        (readme_path, "file"),
        (assets_dir, "dir"),
    ):
        if kind == "file" and not required.is_file():
            errors.append(f"missing required file: {required.relative_to(root)}")
        elif kind == "dir" and not required.is_dir():
            errors.append(f"missing required directory: {required.relative_to(root)}")

    if errors:
        return errors

    raw_manifest = manifest_path.read_text(encoding="utf-8")
    try:
        manifest = tomllib.loads(raw_manifest)
    except tomllib.TOMLDecodeError as exc:
        return [f"profile.toml: invalid TOML ({exc})"]

    errors.extend(validate_manifest(manifest))
    errors.extend(check_privacy_text("profile.toml", raw_manifest, raw_manifest))
    if errors:
        return errors

    # Deterministic zero-drift check against scripts/generate.py
    try:
        gen_mod = load_generator_module(generator_path)
        expected_first = gen_mod.render_all(manifest)
        expected_second = gen_mod.render_all(manifest)
    except Exception as exc:  # noqa: BLE001
        return [f"scripts/generate.py failed during verification: {exc}"]

    if expected_first != expected_second:
        errors.append("scripts/generate.py is non-deterministic across consecutive render_all() calls")

    expected_asset_names: set[str] = set()
    for rel_path_str, expected_content in sorted(expected_first.items()):
        rel_path = Path(rel_path_str)
        target = root / rel_path
        if rel_path.parent == Path("assets"):
            expected_asset_names.add(rel_path.name)
        if not target.is_file():
            errors.append(f"missing generated artifact: {rel_path_str} (run: python3 scripts/generate.py)")
            continue
        actual_content = target.read_text(encoding="utf-8")
        if actual_content != expected_content:
            errors.append(f"drift detected in {rel_path_str} (run: python3 scripts/generate.py)")

    actual_assets = {p.name for p in assets_dir.iterdir() if p.is_file()}
    orphans = sorted(actual_assets - expected_asset_names)
    if orphans:
        errors.append(f"orphaned files in assets/: {orphans}")

    # Validate every generated SVG
    for asset_name in sorted(expected_asset_names):
        asset_path = assets_dir / asset_name
        if asset_path.is_file():
            errors.extend(check_svg_file(asset_path, is_hero=asset_name.startswith("hero-")))

    # Validate README.md
    if readme_path.is_file():
        errors.extend(check_readme(readme_path.read_text(encoding="utf-8"), manifest))

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify AttackerIV Profile README invariants.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root to verify (defaults to parent of scripts/).",
    )
    args = parser.parse_args(argv)
    errors = verify_repo(args.root.resolve())
    if errors:
        print("VERIFICATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("VERIFICATION PASSED: manifest, Theme Pair SVGs, README, and Privacy Boundary are clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
