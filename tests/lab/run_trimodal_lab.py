#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Offline trimodal lab runner (Virgin / Nominal / Degraded) for REQ-007 & REQ-009."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path("/app")
MAX_PASS_BYTES = 2048
MAX_FAIL_BYTES = 8192
MAX_LLMS_BYTES = 4096


def _run_py(script: str, args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / script), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _check_virgin() -> dict[str, Any]:
    virgin_cfg = REPO_ROOT / "tests" / "lab" / "virgin" / "zensical.toml"
    res_llms = _run_py(
        "generate-llms-txt.py", ["--config", str(virgin_cfg), "--check", "--json"]
    )
    res_val = _run_py(
        "validate-docs.py",
        ["--en-config", str(virgin_cfg), "--es-config", str(virgin_cfg), "--json"],
    )
    ok = (
        res_llms.returncode == 2
        and res_val.returncode == 2
        and len(res_llms.stderr.encode("utf-8")) <= MAX_FAIL_BYTES
        and len(res_val.stderr.encode("utf-8")) <= MAX_FAIL_BYTES
    )
    return {
        "scenario": "virgin",
        "passed": ok,
        "llms_rc": res_llms.returncode,
        "validate_rc": res_val.returncode,
    }


def _check_nominal(tmp_dir: Path) -> dict[str, Any]:
    en_cfg = REPO_ROOT / "zensical.toml"
    es_cfg = REPO_ROOT / "zensical.es.toml"
    site_dir = tmp_dir / "site-nominal"
    for rel in (
        "index.html",
        "es/index.html",
        "_headers",
        "_routes.json",
        "llms.txt",
        "llms-full.txt",
        "sitemap.xml",
        "es/sitemap.xml",
        "assets/logo.svg",
        "es/assets/logo.svg",
        "favicon.ico",
        "favicons/favicon.svg",
        "es/favicons/favicon.svg",
        "favicons/favicon-32x32.png",
        "favicons/favicon-48x48.png",
        "favicons/apple-touch-icon.png",
        "favicons/icon-192.png",
        "favicons/icon-512.png",
        "favicons/icon-512-maskable.png",
        "favicons/site.webmanifest",
        "brand/og-default.jpg",
    ):
        target = site_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("ok\n", encoding="utf-8")

    res_llms = _run_py(
        "generate-llms-txt.py", ["--config", str(en_cfg), "--check", "--json"]
    )
    res_val = _run_py(
        "validate-docs.py",
        [
            "--en-config",
            str(en_cfg),
            "--es-config",
            str(es_cfg),
            "--site-dir",
            str(site_dir),
            "--json",
        ],
    )
    llms_bytes = (REPO_ROOT / "website" / "docs" / "llms.txt").stat().st_size
    ok = (
        res_llms.returncode == 0
        and res_val.returncode == 0
        and llms_bytes <= MAX_LLMS_BYTES
        and len(res_llms.stdout.encode("utf-8")) <= MAX_PASS_BYTES
        and len(res_val.stdout.encode("utf-8")) <= MAX_PASS_BYTES
    )
    return {
        "scenario": "nominal",
        "passed": ok,
        "llms_bytes": llms_bytes,
        "validate_json_bytes": len(res_val.stdout.encode("utf-8")),
    }


def _check_degraded(tmp_dir: Path) -> dict[str, Any]:
    deg_dir = tmp_dir / "degraded"
    shutil.copytree(REPO_ROOT / "tests" / "lab" / "degraded", deg_dir)
    # Inject synthetic SEC-06 pattern and spec leak into site/ strictly inside ephemeral /tmp
    secret_tok = "ghp_" + ("A" * 24)
    (deg_dir / "docs-en" / "index.md").write_text(
        (deg_dir / "docs-en" / "index.md").read_text(encoding="utf-8")
        + f"\nToken: {secret_tok}\n",
        encoding="utf-8",
    )
    leaked_site = deg_dir / "site-leaked"
    (leaked_site / "specs").mkdir(parents=True)
    (leaked_site / "specs" / "leak.html").write_text("leaked\n", encoding="utf-8")

    res_val = _run_py(
        "validate-docs.py",
        [
            "--en-config",
            str(deg_dir / "zensical.toml"),
            "--es-config",
            str(deg_dir / "zensical.es.toml"),
            "--site-dir",
            str(leaked_site),
            "--json",
        ],
    )
    parsed = json.loads(res_val.stderr)
    codes = {item["code"] for item in parsed.get("findings", [])}
    required_codes = {
        "DOCS-VAL-PARITY",
        "DOCS-VAL-SLUG",
        "DOCS-VAL-CSS",
        "DOCS-VAL-BRAND",
        "DOCS-VAL-SPEC",
        "DOCS-VAL-SEC06",
        "DOCS-VAL-LINK",
        "DOCS-VAL-ANCHOR",
        "DOCS-VAL-SITE",
    }
    ok = (
        res_val.returncode == 1
        and len(res_val.stderr.encode("utf-8")) <= MAX_FAIL_BYTES
        and required_codes <= codes
    )
    return {
        "scenario": "degraded",
        "passed": ok,
        "validate_rc": res_val.returncode,
        "detected_codes": sorted(codes),
    }


def main() -> int:
    """Execute Virgin, Nominal, and Degraded trimodal scenarios."""
    json_mode = os.environ.get("DOCS11X_LAB_JSON", "0") == "1"
    with tempfile.TemporaryDirectory(prefix="docs11x-lab-") as raw_tmp:
        tmp_dir = Path(raw_tmp)
        results = [_check_virgin(), _check_nominal(tmp_dir), _check_degraded(tmp_dir)]

    all_passed = all(item["passed"] for item in results)
    payload = {
        "schema_version": "1.0.0",
        "command": "run-docs-lab.sh",
        "status": "PASS" if all_passed else "FAIL",
        "exit_code": 0 if all_passed else 1,
        "diagnostic_code": "DOCS-LAB-000" if all_passed else "DOCS-LAB-001",
        "scenarios": results,
    }
    if json_mode:
        stream = sys.stdout if all_passed else sys.stderr
        print(json.dumps(payload, separators=(",", ":")), file=stream)
    else:
        for item in results:
            mark = "PASS" if item["passed"] else "FAIL"
            print(f"[{mark}] trimodal:{item['scenario']}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
