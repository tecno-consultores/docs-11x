# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Brand identity, UI-11X-03 favicon, OpenGraph, and footer social icon validators."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REQUIRED_MIRRORED_BRAND_ASSETS: tuple[str, ...] = (
    "assets/logo.svg",
    "favicons/favicon.svg",
)

REQUIRED_EN_BRAND_ASSETS: tuple[str, ...] = (
    "favicon.ico",
    "favicons/favicon-32x32.png",
    "favicons/favicon-48x48.png",
    "favicons/apple-touch-icon.png",
    "favicons/icon-192.png",
    "favicons/icon-512.png",
    "favicons/icon-512-maskable.png",
    "favicons/site.webmanifest",
    "brand/og-default.jpg",
)

REQUIRED_SOCIAL_BRAND_ICONS: dict[str, str] = {
    "qa-11x.tecnoconsultores.net": "brand/qa-11x",
    "ops-11x.tecnoconsultores.net": "brand/ops-11x",
}


@dataclass(frozen=True)
class Finding:
    """Single documentation or brand validation violation."""

    code: str
    path: str
    message: str

    def to_dict(self) -> dict[str, str]:
        """Serialize finding into compact dictionary."""
        return {"code": self.code, "path": self.path, "message": self.message}


def is_nonempty_file(path: Path) -> bool:
    """Return True when path exists as a regular non-empty file."""
    return path.is_file() and path.stat().st_size > 0


def check_mirrored_brand_pair(en_root: Path, es_root: Path, rel: str) -> Finding | None:
    """Verify EN and ES mirrored brand SVG exists and is byte-identical."""
    en_asset = en_root / rel
    es_asset = es_root / rel
    if not is_nonempty_file(en_asset) or not is_nonempty_file(es_asset):
        return Finding(
            "DOCS-VAL-BRAND",
            rel,
            "Missing or empty brand SVG in EN or ES docs",
        )
    if en_asset.read_bytes() != es_asset.read_bytes():
        return Finding(
            "DOCS-VAL-BRAND",
            rel,
            f"EN and ES {rel} are not byte-identical",
        )
    return None


def check_brand_assets(en_root: Path, es_root: Path) -> list[Finding]:
    """Validate mirrored EN/ES SVGs and canonical EN UI-11X-03/OG brand assets."""
    mirrored = [
        err
        for rel in REQUIRED_MIRRORED_BRAND_ASSETS
        if (err := check_mirrored_brand_pair(en_root, es_root, rel)) is not None
    ]
    en_only = [
        Finding("DOCS-VAL-BRAND", rel, "Missing or empty UI-11X-03/OG brand asset")
        for rel in REQUIRED_EN_BRAND_ASSETS
        if not is_nonempty_file(en_root / rel)
    ]
    return mirrored + en_only


def _expected_social_icon(link: str) -> str | None:
    for host, expected in REQUIRED_SOCIAL_BRAND_ICONS.items():
        if host in link:
            return expected
    return None


def _check_social_entry(
    entry: dict[str, Any], icons_dir: Path, cfg_name: str
) -> list[Finding]:
    icon = str(entry.get("icon", ""))
    expected = _expected_social_icon(str(entry.get("link", "")))
    findings: list[Finding] = []
    if expected is not None and icon != expected:
        findings.append(
            Finding(
                "DOCS-VAL-BRAND",
                cfg_name,
                f"Portal social link must use '{expected}' (got '{icon}')",
            )
        )
    if icon.startswith("brand/") and not is_nonempty_file(icons_dir / f"{icon}.svg"):
        findings.append(
            Finding(
                "DOCS-VAL-BRAND",
                f".icons/{icon}.svg",
                f"Missing custom social brand SVG referenced by {cfg_name}",
            )
        )
    return findings


def check_social_brand_icons(config_path: Path) -> list[Finding]:
    """Validate Zensical footer social links use custom Direction C brand SVGs."""
    project = tomllib.loads(config_path.read_text(encoding="utf-8")).get("project", {})
    social = project.get("extra", {}).get("social", [])
    custom_dir = str(project.get("theme", {}).get("custom_dir", "website/overrides"))
    icons_dir = (config_path.parent / custom_dir / ".icons").resolve()
    findings: list[Finding] = []
    for entry in social:
        findings.extend(_check_social_entry(entry, icons_dir, config_path.name))
    return findings
