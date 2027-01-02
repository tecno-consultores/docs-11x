# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Unit and contract verification for docs-11x portal, Python engines, CI, and governance."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tomllib
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
DOCS_ROOT = REPO_ROOT / "website" / "docs"
DOCS_ES_ROOT = REPO_ROOT / "website" / "docs-es"
ZENSICAL_TOML = REPO_ROOT / "zensical.toml"
ZENSICAL_ES_TOML = REPO_ROOT / "zensical.es.toml"
LLMS_SCRIPT = REPO_ROOT / "scripts" / "generate-llms-txt.py"
VALIDATE_SCRIPT = REPO_ROOT / "scripts" / "validate-docs.py"
DEPLOY_SCRIPT = REPO_ROOT / "scripts" / "deploy-cloudflare.sh"
QA_CLI_SCRIPT = REPO_ROOT / "scripts" / "run-qa11x-cli.sh"
LAB_SCRIPT = REPO_ROOT / "scripts" / "run-docs-lab.sh"


def _load_script_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_req_001_bilingual_zensical_theme_overrides_and_parity() -> None:
    """REQ-001: Dual EN/ES Zensical config, 5 tabs, DevSecOps 11X CSS, switcher, hreflang."""
    en = tomllib.loads(ZENSICAL_TOML.read_text(encoding="utf-8"))["project"]
    es = tomllib.loads(ZENSICAL_ES_TOML.read_text(encoding="utf-8"))["project"]

    assert en["site_url"] == "https://docs-11x.tecnoconsultores.net/"
    assert en["docs_dir"] == "website/docs"
    assert en["site_dir"] == "site"
    assert en["theme"]["language"] == "en"
    assert en["theme"]["font"] is False
    assert en["theme"]["custom_dir"] == "website/overrides"
    assert "stylesheets/extra.css" in en["extra_css"]
    assert (
        en["markdown_extensions"]["pymdownx"]["highlight"]["anchor_linenums"] is False
    )

    assert es["site_url"] == "https://docs-11x.tecnoconsultores.net/es/"
    assert es["docs_dir"] == "website/docs-es"
    assert es["site_dir"] == "site/es"
    assert es["theme"]["language"] == "es"
    assert es["theme"]["font"] is False
    assert es["theme"]["custom_dir"] == "website/overrides"
    assert "stylesheets/extra.css" in es["extra_css"]
    assert (
        es["markdown_extensions"]["pymdownx"]["highlight"]["anchor_linenums"] is False
    )

    assert len(en["nav"]) == 6
    assert len(es["nav"]) == 6
    assert en["nav"][0] == {"Home": "index.md"}
    assert es["nav"][0] == {"Inicio": "index.md"}
    assert en["nav"][-1] == {"Downloads": "downloads.md"}
    assert es["nav"][-1] == {"Descargas": "downloads.md"}
    assert "navigation.tabs" in en["theme"]["features"]
    assert "navigation.tabs" in es["theme"]["features"]

    # Dark-first palette with Light and System toggle
    assert en["theme"]["palette"][0]["scheme"] == "slate"
    assert en["theme"]["palette"][1]["scheme"] == "default"
    assert en["theme"]["palette"][2]["media"] == "(prefers-color-scheme)"

    # Byte-identical DevSecOps 11X CSS with Electric Cyan + Tecno Consultores green
    en_css = (DOCS_ROOT / "stylesheets" / "extra.css").read_bytes()
    es_css = (DOCS_ES_ROOT / "stylesheets" / "extra.css").read_bytes()
    assert en_css == es_css
    css_text = en_css.decode("utf-8")
    assert "#22d3ee" in css_text
    assert "#0891b2" in css_text
    assert "#46b074" in css_text

    # Overrides: hreflang="x-default" and route-preserving EN<->ES switcher
    main_html = (REPO_ROOT / "website" / "overrides" / "main.html").read_text(
        encoding="utf-8"
    )
    assert 'hreflang="x-default"' in main_html
    assert "https://docs-11x.tecnoconsultores.net/" in main_html

    alt_html = (
        REPO_ROOT / "website" / "overrides" / "partials" / "alternate.html"
    ).read_text(encoding="utf-8")
    assert 'aria-current="page"' in alt_html
    assert "https://docs-11x.tecnoconsultores.net" in alt_html


def test_req_002_all_10_repos_13_skills_ops_and_phase2_slugs() -> None:
    """REQ-002: Complete EN/ES documentation covering 10 QA repos, 13 skills, Ops-11X, integration."""
    val_mod = _load_script_module("validate_docs_req002", VALIDATE_SCRIPT)
    findings, stats = val_mod.validate_portal(ZENSICAL_TOML, ZENSICAL_ES_TOML)
    assert findings == [], f"Unexpected findings: {findings}"
    assert stats["en_pages"] == 93
    assert stats["es_pages"] == 93
    assert stats["phase2_slugs"] == 27

    for slug in val_mod.REQUIRED_PHASE2_SLUGS:
        assert (DOCS_ROOT / slug).is_file()
        assert (DOCS_ES_ROOT / slug).is_file()


def test_req_003_generate_llms_txt_full_branch_and_cli(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """REQ-003: Deterministic llms.txt (<=4096 B), llms-full.txt, --check, --json, and error paths."""
    mod = _load_script_module("generate_llms_txt_req003", LLMS_SCRIPT)

    # Repo check passes in text and --json modes
    assert mod.main(["--config", str(ZENSICAL_TOML), "--check"]) == 0
    assert mod.main(["--config", str(ZENSICAL_TOML), "--check", "--json"]) == 0
    ok_json = json.loads(capsys.readouterr().out)
    assert ok_json["status"] == "PASS"
    assert ok_json["llms_txt_bytes"] <= 4096

    # Helper branches: canonical URL, non-dict nav entry, non-str/list value, summary skip
    assert mod._canonical_url("https://docs-11x.tecnoconsultores.net/", "index.md") == (
        "https://docs-11x.tecnoconsultores.net/"
    )
    assert mod._canonical_url(
        "https://docs-11x.tecnoconsultores.net/", "mcp/index.md"
    ) == ("https://docs-11x.tecnoconsultores.net/mcp/")
    assert mod._canonical_url("https://docs-11x.tecnoconsultores.net/", "raw.txt") == (
        "https://docs-11x.tecnoconsultores.net/raw.txt"
    )
    assert mod._flatten_entry("ignored", 123, "Overview", "") == []
    assert mod._flatten_nav(["not-a-dict", {"Home": "index.md"}]) == [
        mod.NavPage("Overview", "", "Home", "index.md")
    ]
    assert mod._extract_first_summary("# Only Heading\n---\n") == ""

    # Isolated sample tests write + stale --check + --json error budgets
    sample_docs = tmp_path / "website" / "docs"
    (sample_docs / "group").mkdir(parents=True)
    (sample_docs / "index.md").write_text(
        "# Home\n\nIntro paragraph.\n", encoding="utf-8"
    )
    (sample_docs / "group" / "a.md").write_text("# A\n", encoding="utf-8")
    cfg = tmp_path / "zensical.toml"
    cfg.write_text(
        '[project]\nsite_name = "demo"\nsite_description = "Desc"\n'
        'site_url = "https://docs-11x.tecnoconsultores.net/"\ndocs_dir = "website/docs"\n'
        'nav = [{ "Home" = "index.md" }, { "Cat" = [{ "Items" = [{ "A" = "group/a.md" }] }] }]\n',
        encoding="utf-8",
    )
    assert mod.main(["--config", str(cfg), "--check"]) == 1
    assert "Stale or missing" in capsys.readouterr().err
    assert mod.main(["--config", str(cfg), "--check", "--json"]) == 1
    stale_json = json.loads(capsys.readouterr().err)
    assert stale_json["diagnostic_code"] == "DOCS-LLMS-001"
    assert not (sample_docs / "llms.txt").exists()

    assert mod.main(["--config", str(cfg)]) == 0
    assert mod.main(["--config", str(cfg), "--check"]) == 0

    # Error paths: empty nav, path escape, specs path, missing page, >4096 B overflow
    empty_cfg = tmp_path / "empty.toml"
    empty_cfg.write_text(
        '[project]\nsite_name="x"\nsite_description="y"\nsite_url="https://x/"\nnav=[]\n',
        encoding="utf-8",
    )
    assert mod.main(["--config", str(empty_cfg), "--json"]) == 2
    assert json.loads(capsys.readouterr().err)["exit_code"] == 2

    with pytest.raises(ValueError, match="escapes"):
        mod._resolve_doc_path(sample_docs, "../../etc/passwd")
    with pytest.raises(ValueError, match="specs"):
        mod._resolve_doc_path(sample_docs, "specs/internal.md")
    with pytest.raises(FileNotFoundError, match="Missing"):
        mod._resolve_doc_path(sample_docs, "missing.md")

    huge_meta = mod.SiteMeta("x", "d" * 4200, "https://x/", sample_docs)
    with pytest.raises(ValueError, match="exceeds 4096"):
        mod._render_llms_index(huge_meta, [mod.NavPage("Home", "", "Home", "index.md")])


def test_req_004_validate_docs_all_checks_and_json_caps(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """REQ-004: validate-docs.py covers parity, links, anchors, specs, SEC-06, CSS, slugs, caps."""
    mod = _load_script_module("validate_docs_req004", VALIDATE_SCRIPT)

    # Repo PASS in text and --json modes
    assert (
        mod.main(
            ["--en-config", str(ZENSICAL_TOML), "--es-config", str(ZENSICAL_ES_TOML)]
        )
        == 0
    )
    assert "[PASS]" in capsys.readouterr().out
    assert (
        mod.main(
            [
                "--en-config",
                str(ZENSICAL_TOML),
                "--es-config",
                str(ZENSICAL_ES_TOML),
                "--json",
            ]
        )
        == 0
    )
    out = capsys.readouterr().out
    assert len(out.encode("utf-8")) <= 2048
    assert json.loads(out)["status"] == "PASS"

    # Helper branches: nav values, duplicate heading anchors, empty heading, non-md links
    assert mod._iter_nav_value(42) == []
    assert mod._iter_nav_paths(["skip", {"A": "a.md"}]) == ["a.md"]
    anchors = mod._extract_anchors(
        "# Title\n## Title\n### !!!\n```md\n# Ignored\n```\n"
    )
    assert anchors == {"title", "title-1"}

    # Build broken fixture covering every finding category
    en_docs = tmp_path / "en"
    es_docs = tmp_path / "es"
    (en_docs / "stylesheets").mkdir(parents=True)
    (es_docs / "stylesheets").mkdir(parents=True)
    (en_docs / "stylesheets" / "extra.css").write_text(
        "body{color:red}\n", encoding="utf-8"
    )
    (es_docs / "stylesheets" / "extra.css").write_text(
        "body{color:blue}\n", encoding="utf-8"
    )
    secret_val = "ghp_" + ("Z" * 24)
    (en_docs / "index.md").write_text(
        "# Home\n\n"
        "[Ext](https://example.com)\n"
        "[Escape](../../outside.md)\n"
        "[Broken](missing.md)\n"
        "[BadAnchor](#does-not-exist)\n"
        "[GoodAnchor](#home)\n"
        f"docs/specs/bad.spec.md {secret_val}\n",
        encoding="utf-8",
    )
    (es_docs / "other.md").write_text("# Otro\n", encoding="utf-8")
    en_cfg = tmp_path / "en.toml"
    es_cfg = tmp_path / "es.toml"
    en_cfg.write_text(
        '[project]\ndocs_dir="en"\nnav=[{"Home"="index.md"},{"S"="specs/x.md"},{"M"="nope.md"}]\n',
        encoding="utf-8",
    )
    es_cfg.write_text(
        '[project]\ndocs_dir="es"\nnav=[{"Otro"="other.md"}]\n', encoding="utf-8"
    )
    site_dir = tmp_path / "site"
    (site_dir / "specs").mkdir(parents=True)
    (site_dir / "specs" / "leaked.html").write_text("x", encoding="utf-8")

    assert (
        mod.main(
            [
                "--en-config",
                str(en_cfg),
                "--es-config",
                str(es_cfg),
                "--site-dir",
                str(site_dir),
            ]
        )
        == 1
    )
    assert "[DOCS-VAL-" in capsys.readouterr().err

    assert (
        mod.main(
            [
                "--en-config",
                str(en_cfg),
                "--es-config",
                str(es_cfg),
                "--site-dir",
                str(site_dir),
                "--json",
            ]
        )
        == 1
    )
    err_json = capsys.readouterr().err
    assert len(err_json.encode("utf-8")) <= 8192
    codes = {f["code"] for f in json.loads(err_json)["findings"]}
    assert {
        "DOCS-VAL-PARITY",
        "DOCS-VAL-SPEC",
        "DOCS-VAL-MISSING",
        "DOCS-VAL-SLUG",
        "DOCS-VAL-CSS",
        "DOCS-VAL-BRAND",
        "DOCS-VAL-SEC06",
        "DOCS-VAL-LINK",
        "DOCS-VAL-ANCHOR",
        "DOCS-VAL-SITE",
    } <= codes

    # Diverged brand SVG branch + missing CSS branch + truncation cap + invalid TOML exit 2
    (en_docs / "assets").mkdir(parents=True)
    (es_docs / "assets").mkdir(parents=True)
    (en_docs / "assets" / "logo.svg").write_text("<svg>en</svg>\n", encoding="utf-8")
    (es_docs / "assets" / "logo.svg").write_text("<svg>es</svg>\n", encoding="utf-8")
    from scripts.brand_rules import check_mirrored_brand_pair

    diverged = check_mirrored_brand_pair(en_docs, es_docs, "assets/logo.svg")
    assert diverged is not None
    assert diverged.code == "DOCS-VAL-BRAND"
    assert "not byte-identical" in diverged.message

    (en_docs / "stylesheets" / "extra.css").unlink()
    assert mod._check_css_parity(en_docs, es_docs)[0].code == "DOCS-VAL-CSS"

    many = [mod.Finding("DOCS-VAL-LINK", f"p{i}.md", "m" * 120) for i in range(120)]
    capped = mod._cap_json_payload(many, {"findings": len(many)})
    assert len(capped.encode("utf-8")) <= 8192
    assert json.loads(capped)["truncated"] is True

    bad_cfg = tmp_path / "bad.toml"
    bad_cfg.write_text('[project]\ndocs_dir="en"\nnav=[]\n', encoding="utf-8")
    assert (
        mod.main(["--en-config", str(bad_cfg), "--es-config", str(bad_cfg), "--json"])
        == 2
    )
    assert json.loads(capsys.readouterr().err)["exit_code"] == 2
    assert mod.main(["--en-config", str(bad_cfg), "--es-config", str(bad_cfg)]) == 2
    assert "Error:" in capsys.readouterr().err


def test_req_005_docker_compose_docs_and_qa_hardening() -> None:
    """REQ-005: Pinned Zensical & QA Compose files enforce non-root, read_only, network_mode none."""
    docs_compose = (REPO_ROOT / "docker-compose.docs.yml").read_text(encoding="utf-8")
    for token in (
        "zensical/zensical@sha256:15a49523da2c9c2b306f7aa757ce97dbfab7b7aede0fc157e322a2013c01f75c",
        "read_only: true",
        "no-new-privileges:true",
        "- ALL",
        "network_mode: none",
        "127.0.0.1:8000:8000",
        "docs-build:",
        "docs-build-es:",
        "docs-serve:",
        "docs-serve-es:",
        'restart: "no"',
    ):
        assert token in docs_compose

    qa_compose = (REPO_ROOT / "docker-compose.qa.yml").read_text(encoding="utf-8")
    qa_active = "\n".join(
        line for line in qa_compose.splitlines() if not line.lstrip().startswith("#")
    )
    assert "sinfallas/base-python-uv:3.15@sha256:" in qa_active
    assert "sinfallas/base-bash-qa@sha256:" in qa_active
    assert "docker.sock" not in qa_active


def test_req_006_cloudflare_deployer_headers_and_exit2_guards(tmp_path: Path) -> None:
    """REQ-006: wrangler.toml, OSHP _headers, pinned deployer, and exit-2 permission/artifact guards."""
    wrangler = tomllib.loads((REPO_ROOT / "wrangler.toml").read_text(encoding="utf-8"))
    assert wrangler["name"] == "docs-11x"
    assert wrangler["pages_build_output_dir"] == "site"

    headers = (DOCS_ROOT / "_headers").read_text(encoding="utf-8")
    for token in (
        "X-Content-Type-Options: nosniff",
        "X-Frame-Options: DENY",
        "Strict-Transport-Security:",
        "Content-Security-Policy:",
        "/llms.txt",
        "/llms-full.txt",
        "Content-Type: text/plain; charset=utf-8",
        "/assets/*",
        "/es/assets/*",
    ):
        assert token in headers

    robots = (DOCS_ROOT / "robots.txt").read_text(encoding="utf-8")
    assert "Sitemap: https://docs-11x.tecnoconsultores.net/sitemap.xml" in robots
    assert "Sitemap: https://docs-11x.tecnoconsultores.net/es/sitemap.xml" in robots

    dockerfile = (REPO_ROOT / "website" / "deployer" / "Dockerfile").read_text(
        encoding="utf-8"
    )
    assert "sinfallas/base-node-ionic:26@sha256:3349056a" in dockerfile
    assert "USER appuser" in dockerfile
    assert "pnpm install --frozen-lockfile" in dockerfile
    assert (REPO_ROOT / "website" / "deployer" / "pnpm-lock.yaml").is_file()

    # Executable modes (QA-GIT-MODE-01)
    for script in (
        LLMS_SCRIPT,
        VALIDATE_SCRIPT,
        DEPLOY_SCRIPT,
        QA_CLI_SCRIPT,
        LAB_SCRIPT,
    ):
        assert script.stat().st_mode & stat.S_IXUSR

    # Insecure 0644 .env.cloudflare must abort with exit 2
    bad_env = tmp_path / ".env.cloudflare"
    bad_env.write_text("CLOUDFLARE_API_TOKEN=dummy\n", encoding="utf-8")
    os.chmod(bad_env, 0o644)
    res_perm = subprocess.run(
        [str(DEPLOY_SCRIPT), "--dry-run", "--env-file", str(bad_env)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_perm.returncode == 2
    assert "Insecure permissions" in res_perm.stderr

    # Missing site/ artifacts must abort with exit 2 (works with /tmp mounted noexec)
    fake_root = tmp_path / "repo"
    fake_root.mkdir(parents=True)
    shutil.copy2(REPO_ROOT / "wrangler.toml", fake_root / "wrangler.toml")
    res_miss = subprocess.run(
        ["bash", str(DEPLOY_SCRIPT), "--dry-run"],
        env={**os.environ, "DOCS11X_REPO_ROOT": str(fake_root)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert res_miss.returncode == 2


def test_req_007_pure_thin_repo_enterprise_governance() -> None:
    """REQ-007: Enterprise Pure Thin-Repo config, bounded AGENTS/llms, bilingual docs, 0 vendored scripts."""
    cfg = json.loads((REPO_ROOT / ".qa-11x.json").read_text(encoding="utf-8"))
    assert cfg["schemaVersion"] == 3
    assert cfg["tier"] == "enterprise"
    assert cfg["tierConfirmedByUser"] is True
    assert cfg["stacks"] == ["python", "bash-scripts"]

    assert not (REPO_ROOT / ".agents" / "scripts").exists()
    assert (REPO_ROOT / "AGENTS.md").stat().st_size <= 8192
    assert (REPO_ROOT / "llms.txt").stat().st_size <= 4096

    for base in (
        "README",
        "CHANGELOG",
        "ROADMAP",
        "TESTING",
        "SECURITY",
        "CONTRIBUTING",
        "CODE_OF_CONDUCT",
    ):
        assert (REPO_ROOT / f"{base}.md").is_file()
        assert (REPO_ROOT / f"{base}.es.md").is_file()

    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    for entry in ("/site/", ".cache/", ".env.cloudflare", "/propuestas/"):
        assert entry in gitignore
    trivy_cfg = (REPO_ROOT / ".trivy.yaml").read_text(encoding="utf-8")
    assert "**/site" in trivy_cfg
    assert "**/propuestas" in trivy_cfg
    assert (REPO_ROOT / "lefthook.yml").is_file()


def test_req_008_and_req_010_readonly_ci_and_local_sovereignty() -> None:
    """REQ-008 & REQ-010: Verification-only CI (contents: read, SHA-40, 0 deploy/push) & sovereignty."""
    workflows = list((REPO_ROOT / ".github" / "workflows").glob("*.y*ml"))
    assert len(workflows) == 1
    assert workflows[0].name == "ci.yml"
    ci_text = workflows[0].read_text(encoding="utf-8")
    ci_active = "\n".join(
        line for line in ci_text.splitlines() if not line.lstrip().startswith("#")
    )

    assert "contents: read" in ci_active
    assert "persist-credentials: false" in ci_active
    assert "actions/checkout@34e114876b0b11c390a56381ad16ebd13914f8d5" in ci_active
    for forbidden in (
        "wrangler",
        "pages deploy",
        "git push",
        "npm publish",
        "write-all",
    ):
        assert forbidden not in ci_active

    env_example = (REPO_ROOT / ".env.example").read_text(encoding="utf-8")
    assert "CLOUDFLARE_API_TOKEN=" in env_example
    assert "CLOUDFLARE_ACCOUNT_ID=" in env_example


def test_req_009_site_check_rejects_specs_and_missing_artifacts(tmp_path: Path) -> None:
    """REQ-009: Compiled site validation fails on *spec* artifacts or missing core outputs."""
    val_mod = _load_script_module("validate_docs_req009", VALIDATE_SCRIPT)
    site_dir = tmp_path / "site"
    for rel in val_mod.REQUIRED_SITE_ARTIFACTS:
        p = site_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("ok\n", encoding="utf-8")
    allowed_skill = site_dir / "mcp" / "skills" / "qa-11x-spec-driven" / "index.html"
    allowed_skill.parent.mkdir(parents=True, exist_ok=True)
    allowed_skill.write_text("ok\n", encoding="utf-8")
    assert val_mod._check_site_dir(site_dir) == []

    # Removing one required artifact fails
    (site_dir / "es" / "index.html").unlink()
    assert any(f.code == "DOCS-VAL-SITE" for f in val_mod._check_site_dir(site_dir))

    # Leaking a *spec* file fails
    (site_dir / "es" / "index.html").write_text("ok\n", encoding="utf-8")
    (site_dir / "feature-spec.html").write_text("leak\n", encoding="utf-8")
    assert any(f.code == "DOCS-VAL-SPEC" for f in val_mod._check_site_dir(site_dir))


def test_req_007_run_qa11x_cli_uses_pnpm_not_npm() -> None:
    """REQ-007: Hardened sinfallas/base-node-ionic:26 blocks npm/npx; wrapper must use pnpm."""
    cli_script = (REPO_ROOT / "scripts" / "run-qa11x-cli.sh").read_text(
        encoding="utf-8"
    )
    active = "\n".join(
        line for line in cli_script.splitlines() if not line.lstrip().startswith("#")
    )
    assert "npm install" not in active
    assert "npx " not in active
    assert "pnpm add --dir /qa11x-cli --ignore-scripts" in active
    assert "pnpm dlx --yes" in active
    assert "pnpm_config_store_dir=/tmp/.pnpm-store" in active
    assert "pnpm_config_ignore_scripts=true" in active
    assert "pnpm_config_manage_package_manager_versions=false" in active


def test_req_002_ops11x_four_piece_distribution_parity() -> None:
    """REQ-002: Ops-11X EN/ES docs maintain evergreen 4-piece distribution parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        ops_index = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        ops_quick = (docs_root / "ops-11x" / "quickstart.md").read_text(
            encoding="utf-8"
        )
        ops_engine = (docs_root / "ops-11x" / "engine-and-rules.md").read_text(
            encoding="utf-8"
        )
        ops_pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        mcp_ops = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )

        for token in (
            "https://pypi.org/project/ops-11x/",
            "@sinfallas/mcp-ops-11x",
            "io.github.tecno-consultores/mcp-ops-11x",
            "sinfallas/base-ops-11x",
            "ppa:sinfallas/stuff",
            "contracts/v2.0.0-freeze.json",
        ):
            assert token in ops_index
        assert "uv tool install ops-11x" in ops_quick
        assert "sinfallas/base-ops-11x@sha256:<DIGEST>" in ops_quick
        assert "base-ops-11x:1.0.2" not in ops_quick
        assert "0a3ca53f" not in ops_pkg
        assert "sinfallas/base-ops-11x@sha256:<DIGEST>" in ops_pkg
        assert "ops-11x-target-host" in ops_pkg
        assert "https://pypi.org/project/ops-11x/" in ops_engine
        assert "OPS-IMG-SYNTHETIC-DIGEST" in ops_engine
        assert "execFileSync" not in ops_engine
        assert "OPS11X_PYTHON_BIN" in mcp_ops
        assert "engineBridge.ts" in mcp_ops
        assert "dr_receipt_path" in mcp_ops
        assert "io.github.tecno-consultores/mcp-ops-11x" in mcp_ops
        assert "execFileSync" not in mcp_ops
        assert '"mcpServers"' in mcp_ops
        assert "contracts/v1.0.0-freeze.json" in contracts
        assert "contracts/v1.1.0-freeze.json" in contracts
        assert "mcp_tools_catalog_sha256" in contracts


def test_req_011_to_req_014_proxmox_mcp_and_mygit_consolidation() -> None:
    """REQ-011, REQ-012, REQ-013, REQ-014: Proxmox MCP (4) & mygit (11) EN/ES parity & catalog."""
    proxmox_pages = (
        "proxmox-mcp/index.md",
        "proxmox-mcp/tools-and-profiles.md",
        "proxmox-mcp/cis-cve-and-migration.md",
        "proxmox-mcp/deployment-and-semaphore.md",
    )
    mikrotik_pages = (
        "mikrotik-mcp/index.md",
        "mikrotik-mcp/tools-and-profiles.md",
        "mikrotik-mcp/cis-cve-and-drift.md",
        "mikrotik-mcp/setup-http-and-cli.md",
    )
    mygit_pages = (
        "mygit/index.md",
        "mygit/getting-started/installation.md",
        "mygit/getting-started/quick-start.md",
        "mygit/getting-started/why-mygit.md",
        "mygit/guides/configuration.md",
        "mygit/guides/mirroring.md",
        "mygit/guides/releases-and-worktrees.md",
        "mygit/reference/commands.md",
        "mygit/reference/exit-codes.md",
        "mygit/reference/testing-security.md",
        "mygit/ai-agents/playbook.md",
    )
    for docs_root, mikrotik_url in (
        (DOCS_ROOT, "https://ops-11x.tecnoconsultores.net/mikrotik"),
        (DOCS_ES_ROOT, "https://ops-11x.tecnoconsultores.net/es/mikrotik"),
    ):
        for rel in (*proxmox_pages, *mikrotik_pages, *mygit_pages):
            page = docs_root / rel
            assert page.is_file(), f"Missing consolidated page: {page}"
            text = page.read_text(encoding="utf-8")
            assert "mygit.sinfallas.org/llms" not in text
        home_text = (docs_root / "index.md").read_text(encoding="utf-8")
        mcp_text = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        mk_index = (docs_root / "mikrotik-mcp" / "index.md").read_text(encoding="utf-8")
        assert "proxmox-mcp/index.md" in home_text
        assert "mikrotik-mcp/index.md" in home_text
        assert "mygit/index.md" in home_text
        assert "@sinfallas/mcp-proxmox-rest" in mcp_text
        assert "@sinfallas/mcp-mikrotik-rest" in mcp_text
        assert "177" in mcp_text
        assert mikrotik_url in mk_index
        assert "mcp-mikrotik-rest.tecnoconsultores.net" not in mk_index
        assert "mcp-mikrotik-rest.tecnoconsultores.net" not in home_text
        assert "mcp-proxmox-rest.tecnoconsultores.net" not in home_text

    llms_bytes = (DOCS_ROOT / "llms.txt").stat().st_size
    assert llms_bytes <= 4096


def _read_png_dimensions(path: Path) -> tuple[int, int]:
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {path}"
    width, height = struct.unpack(">II", raw[16:24])
    return width, height


def test_req_015_direction_c_svg_monogram_and_zensical_config() -> None:
    """REQ-015: Direction C 11X monogram SVG (<1 KB), EN/ES byte parity, and Zensical logo/favicon."""
    for cfg_path in (ZENSICAL_TOML, ZENSICAL_ES_TOML):
        cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))["project"]
        assert cfg["theme"]["logo"] == "assets/logo.svg"
        assert cfg["theme"]["favicon"] == "favicons/favicon.svg"
        assert "logo" not in cfg["theme"].get("icon", {})

    for rel in ("assets/logo.svg", "favicons/favicon.svg"):
        en_svg = (DOCS_ROOT / rel).read_bytes()
        assert en_svg == (DOCS_ES_ROOT / rel).read_bytes()
        assert 0 < len(en_svg) < 1024
        svg_text = en_svg.decode("utf-8")
        assert all(
            tok in svg_text
            for tok in (
                "#070b12",
                "#22d3ee",
                "#46b074",
                "#f1f5f9",
                'viewBox="0 0 64 64"',
            )
        )


def test_req_016_ui11x03_favicons_webmanifest_and_opengraph() -> None:
    """REQ-016..REQ-017: Multi-frame favicon.ico, exact PNG sizes, UI-11X-03 manifest, and OG card."""
    ico = (DOCS_ROOT / "favicon.ico").read_bytes()
    assert struct.unpack("<HHH", ico[:6]) == (0, 1, 3)
    assert [ico[6 + i * 16] for i in range(3)] == [16, 32, 48]

    expected_pngs = {
        "favicons/favicon-32x32.png": (32, 32),
        "favicons/favicon-48x48.png": (48, 48),
        "favicons/apple-touch-icon.png": (180, 180),
        "favicons/icon-192.png": (192, 192),
        "favicons/icon-512.png": (512, 512),
        "favicons/icon-512-maskable.png": (512, 512),
    }
    assert all(
        _read_png_dimensions(DOCS_ROOT / rel) == dims
        for rel, dims in expected_pngs.items()
    )

    icons = json.loads(
        (DOCS_ROOT / "favicons" / "site.webmanifest").read_text(encoding="utf-8")
    )["icons"]
    icon_triples = {(i["sizes"], i["type"], i.get("purpose")) for i in icons}
    assert ("192x192", "image/png", "any") in icon_triples
    assert ("512x512", "image/png", "any") in icon_triples
    assert ("512x512", "image/png", "maskable") in icon_triples

    og = (DOCS_ROOT / "brand" / "og-default.jpg").read_bytes()
    assert og[:3] == b"\xff\xd8\xff"
    assert len(og) > 10_000

    main_html = (REPO_ROOT / "website" / "overrides" / "main.html").read_text(
        encoding="utf-8"
    )
    assert all(
        tok in main_html
        for tok in (
            'href="/favicon.ico" sizes="48x48"',
            'href="/favicons/favicon.svg"',
            'href="/favicons/apple-touch-icon.png"',
            'href="/favicons/site.webmanifest"',
            'property="og:image" content="https://docs-11x.tecnoconsultores.net/brand/og-default.jpg"',
            'name="twitter:card" content="summary_large_image"',
        )
    )

    headers = (DOCS_ROOT / "_headers").read_text(encoding="utf-8")
    assert all(
        route in headers for route in ("/favicons/*", "/es/favicons/*", "/brand/*")
    )


def _portal_social_icons(cfg_path: Path) -> dict[str, str]:
    social = tomllib.loads(cfg_path.read_text(encoding="utf-8"))["project"]["extra"][
        "social"
    ]
    return {
        str(entry["link"]).split("/")[2]: str(entry["icon"])
        for entry in social
        if "tecnoconsultores.net" in str(entry["link"])
    }


def test_req_018_footer_social_brand_monograms() -> None:
    """REQ-018: Footer social links use Direction C QA-11X and Ops-11X monogram SVGs."""
    expected = {
        "qa-11x.tecnoconsultores.net": "brand/qa-11x",
        "ops-11x.tecnoconsultores.net": "brand/ops-11x",
    }
    assert _portal_social_icons(ZENSICAL_TOML) == expected
    assert _portal_social_icons(ZENSICAL_ES_TOML) == expected

    icons_dir = REPO_ROOT / "website" / "overrides" / ".icons" / "brand"
    icon_specs = {
        "qa-11x.svg": ("#070b12", "#22d3ee", "#46b074", "#f1f5f9", "tc-brand-icon"),
        "ops-11x.svg": ("#070b12", "#34d399", "#f59e0b", "#f1f5f9", "tc-brand-icon"),
    }
    for filename, tokens in icon_specs.items():
        svg_bytes = (icons_dir / filename).read_bytes()
        assert 0 < len(svg_bytes) < 1024
        svg_text = svg_bytes.decode("utf-8")
        assert all(tok in svg_text for tok in tokens)

    css = (DOCS_ROOT / "stylesheets" / "extra.css").read_text(encoding="utf-8")
    assert ".md-social__link svg.tc-brand-icon" in css
    assert "fill: none;" in css


def test_req_018_validate_docs_blocks_legacy_or_missing_social_brand_icons(
    tmp_path: Path,
) -> None:
    """REQ-018: validate-docs fails closed on legacy portal social icons or missing custom SVGs."""
    from scripts.brand_rules import check_social_brand_icons

    bad_cfg = tmp_path / "social.toml"
    bad_cfg.write_text(
        '[project]\ndocs_dir="en"\nnav=[{"Home"="index.md"}]\n'
        '[project.theme]\ncustom_dir="overrides"\n'
        '[[project.extra.social]]\nicon="lucide/shield-check"\n'
        'link="https://qa-11x.tecnoconsultores.net/"\n'
        '[[project.extra.social]]\nicon="brand/ops-11x"\n'
        'link="https://ops-11x.tecnoconsultores.net/"\n',
        encoding="utf-8",
    )
    findings = check_social_brand_icons(bad_cfg)
    assert len(findings) == 2
    assert all(f.code == "DOCS-VAL-BRAND" for f in findings)
    assert any("brand/qa-11x" in f.message for f in findings)
    assert any("Missing custom social brand SVG" in f.message for f in findings)


def test_req_019_proposals_inbox_isolation_and_v250_proxmox_sync(
    tmp_path: Path,
) -> None:
    """REQ-019: Single-writer propuestas/ isolation plus mygit v2.5.0 and Proxmox web links."""
    val_mod = _load_script_module("validate_docs_req019", VALIDATE_SCRIPT)

    # Missing /propuestas/ in .gitignore fails closed; adding it passes
    (tmp_path / ".gitignore").write_text("/site/\n", encoding="utf-8")
    missing = val_mod._check_gitignore_proposals(tmp_path)
    assert len(missing) == 1
    assert missing[0].code == "DOCS-VAL-PROPOSALS"
    (tmp_path / ".gitignore").write_text("/site/\n/propuestas/\n", encoding="utf-8")
    assert val_mod._check_gitignore_proposals(tmp_path) == []

    # Proposals files leaked into docs_dir, site/, or llms*.txt fail closed
    en_docs = tmp_path / "en"
    (en_docs / "propuestas").mkdir(parents=True)
    (en_docs / "propuestas" / "draft.md").write_text("# Draft\n", encoding="utf-8")
    (en_docs / "llms.txt").write_text("see propuestas/draft.md\n", encoding="utf-8")
    site_dir = tmp_path / "site"
    (site_dir / "propuestas").mkdir(parents=True)
    (site_dir / "propuestas" / "draft.html").write_text("leak\n", encoding="utf-8")

    assert any(
        f.code == "DOCS-VAL-PROPOSALS"
        for f in val_mod._check_dir_proposals_leak(en_docs, "en")
    )
    assert any(
        f.code == "DOCS-VAL-PROPOSALS"
        for f in val_mod._check_llms_proposals_leak(en_docs)
    )
    assert any(
        f.code == "DOCS-VAL-PROPOSALS"
        for f in val_mod._check_dir_proposals_leak(site_dir, "site")
    )

    # mygit v2.5.0 & Proxmox MCP unified ops-11x product portal links synced across EN & ES
    for docs_root, proxmox_url in (
        (DOCS_ROOT, "https://ops-11x.tecnoconsultores.net/proxmox"),
        (DOCS_ES_ROOT, "https://ops-11x.tecnoconsultores.net/es/proxmox"),
    ):
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        install = (
            docs_root / "mygit" / "getting-started" / "installation.md"
        ).read_text(encoding="utf-8")
        sec = (docs_root / "mygit" / "reference" / "testing-security.md").read_text(
            encoding="utf-8"
        )
        proxmox = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        assert "`mygit-cli`" in home
        assert "https://github.com/sinfallas/mygit.git" in install
        assert "make qa-bats" in sec
        assert "make docs-serve" not in sec
        assert proxmox_url in proxmox
        assert "mcp-proxmox-rest.tecnoconsultores.net" not in proxmox


def test_req_020_qa11x_v324_and_ecosystem_cross_reference_parity() -> None:
    """REQ-020: QA-11X (47 rules), evergreen satellite catalog, QA-LAB-11X-STD, and 16 skills stay synced EN/ES."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        qa_sec = (docs_root / "qa-11x" / "security.md").read_text(encoding="utf-8")
        qa_pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        eco = (docs_root / "qa-11x" / "repos" / "qa-11x-ecosystem.md").read_text(
            encoding="utf-8"
        )
        web = (docs_root / "qa-11x" / "repos" / "qa-11x-website.md").read_text(
            encoding="utf-8"
        )
        ci_ad = (docs_root / "qa-11x" / "repos" / "qa-11x-ci-adapters.md").read_text(
            encoding="utf-8"
        )
        bench = (docs_root / "qa-11x" / "repos" / "qa-11x-bench.md").read_text(
            encoding="utf-8"
        )
        lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        hub = (docs_root / "qa-11x" / "repos" / "qa-11x-hub.md").read_text(
            encoding="utf-8"
        )
        skills = (docs_root / "mcp" / "skills" / "index.md").read_text(encoding="utf-8")

        assert "@sinfallas/mcp-qa-11x" in home
        assert "3.23.2" not in home
        assert "v3.24.0" not in home
        assert "`18`" in home
        assert "48" in qa_sec
        assert "QA-IGNORE-FORBIDDEN" in qa_sec
        assert "TRIVY_OFFLINE_DB_MISSING" in qa_sec
        assert "QA11X_REFERENCE_DATE" in qa_sec
        assert "QA-LAB-11X-STD" in qa_pyr
        assert "QA-LAB-11X-STD" in contracts
        for token in (
            "@sinfallas/mcp-qa-11x",
            "qa-11x-website",
            "qa-11x-lab",
            "qa-11x-ci-adapters",
            "qa-11x-compliance-bundle",
            "qa-11x-bench",
        ):
            assert token in eco
        assert "v1.5.0" not in eco
        assert "ADR-002" in web
        assert "QA-IGNORE-FORBIDDEN" in ci_ad
        assert "@sinfallas/qa-11x-bench" in bench
        assert "QA-LAB-11X-STD" in lab
        assert "sinfallas/qa-11x-hub-api" in hub
        assert "TLSv1.3" in hub
        assert "mikrotik://skill/noc-operator" in skills
        assert "mcp-proxmox-rest" in skills


def test_req_021_ecosystem_map_and_easy_install_guide() -> None:
    """REQ-021: Unified ecosystem interconnection map & easy-install guide exists EN/ES and is cross-linked."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        guide = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        mcp_home = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")

        for token in (
            "mygit",
            "qa-11x",
            "ops-11x",
            "proxmox-mcp",
            "mikrotik-mcp",
            '"mcpServers"',
            '"qa-11x"',
            '"ops-11x"',
            '"proxmox-rest"',
            '"mikrotik-rest"',
        ):
            assert token in guide, f"Missing {token!r} in {docs_root}"

        assert "integration/ecosystem-map-and-setup.md" in home
        assert "../integration/ecosystem-map-and-setup.md" in mcp_home
        assert "../qa-11x/repos/qa-11x-ecosystem.md" in guide
        assert "../ops-11x/index.md" in guide

        eco = (docs_root / "qa-11x" / "repos" / "qa-11x-ecosystem.md").read_text(
            encoding="utf-8"
        )
        for satellite in (
            "qa-11x-website",
            "qa-11x-ui",
            "qa-11x-hub",
            "qa-11x-ci-adapters",
            "qa-11x-fleet-sync",
            "qa-11x-compliance-bundle",
            "qa-11x-lab",
            "qa-11x-bench",
            "qa-11x-ecosystem",
            "QA-GIT-GATE-01",
            "ppa:sinfallas/stuff",
        ):
            assert satellite in eco, f"Missing {satellite!r} in {docs_root}"

        ops = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        for ops_piece in (
            "ops-11x-website",
            "ops-11x-target-host",
            "ops-11x-runner-host",
            "sinfallas/base-ops-11x",
            "@sinfallas/mcp-ops-11x",
            "OPS-DEPLOY-GATE-01",
        ):
            assert ops_piece in ops, f"Missing {ops_piece!r} in {docs_root}"


def test_req_024_downloads_pages_headers_and_print_css() -> None:
    """REQ-024: Bilingual Downloads pages, /downloads/* headers, and @media print CSS."""
    headers = (DOCS_ROOT / "_headers").read_text(encoding="utf-8")
    assert "/downloads/*" in headers
    assert "/downloads/SHA256SUMS.txt" in headers
    assert "/downloads/manifest.json" in headers

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        css = (docs_root / "stylesheets" / "extra.css").read_text(encoding="utf-8")
        assert "downloads.md" in home
        assert "@media print" in css
        assert "SHA256SUMS.txt" in dl
        for slug in (
            "complete",
            "qa-11x",
            "ops-11x",
            "integration",
            "mcp",
            "mygit",
            "development",
        ):
            assert f"docs-11x-{slug}-en.pdf" in dl
            assert f"docs-11x-{slug}-en.epub" in dl
            assert f"docs-11x-{slug}-es.pdf" in dl
            assert f"docs-11x-{slug}-es.epub" in dl

    # Anti-404 guard for AI agents: every clickable URL in llms.txt resolves to a real page
    import re

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    base = "https://docs-11x.tecnoconsultores.net/"
    for url in re.findall(
        r"\((https://docs-11x\.tecnoconsultores\.net/[^)]+)\)", llms_txt
    ):
        rel = url[len(base) :]
        if rel in ("", "es/", "llms-full.txt", "llms.txt"):
            continue
        slug = rel.rstrip("/")
        assert (DOCS_ROOT / f"{slug}.md").is_file() or (
            DOCS_ROOT / slug / "index.md"
        ).is_file(), f"Clickable 404 URL in llms.txt: {url}"


def test_req_026_proxmox_mcp_v110_ga_parity() -> None:
    """Proxmox MCP v1.1.0 GA (PDM RO, OIDC JWKS, live Safe Mode, Node >=20.19.0) synced EN/ES."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        p_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        p_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        p_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        p_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )

        assert "@sinfallas/mcp-proxmox-rest" in mcp_idx
        assert "io.github.tecno-consultores/mcp-proxmox-rest" in mcp_idx
        assert "PDMAPIToken" in p_idx
        assert "doctor --live" in p_idx
        assert "liveSafeMode.ts" in p_tools
        assert "CURATED_SEMAPHORE_PLAYBOOKS" in p_tools
        assert "liveCisCollector.ts" in p_cis
        assert "/apt/versions" in p_cis
        assert "PROXMOX_OIDC_JWKS_URL" in p_dep
        assert "--offline-baseline" in p_dep
        assert "scripts/publicar-mcp.sh" in p_dep
        assert "@sinfallas/mcp-proxmox-rest@latest" in eco
        assert "@sinfallas/mcp-proxmox-rest@1.0.0" not in eco
        assert "init-inventory --output ~/.config/mcp-proxmox-rest/proxmox.yaml" in eco


def test_req_027_qa11x_10_repo_audit_sync_parity() -> None:
    """All 10 QA-11X repository audit-sync corrections stay aligned EN/ES."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        eco = (docs_root / "qa-11x" / "repos" / "qa-11x-ecosystem.md").read_text(
            encoding="utf-8"
        )
        bench = (docs_root / "qa-11x" / "repos" / "qa-11x-bench.md").read_text(
            encoding="utf-8"
        )
        ci_ad = (docs_root / "qa-11x" / "repos" / "qa-11x-ci-adapters.md").read_text(
            encoding="utf-8"
        )
        comp = (
            docs_root / "qa-11x" / "repos" / "qa-11x-compliance-bundle.md"
        ).read_text(encoding="utf-8")
        lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        web = (docs_root / "qa-11x" / "repos" / "qa-11x-website.md").read_text(
            encoding="utf-8"
        )
        fleet = (docs_root / "qa-11x" / "repos" / "qa-11x-fleet-sync.md").read_text(
            encoding="utf-8"
        )
        hub = (docs_root / "qa-11x" / "repos" / "qa-11x-hub.md").read_text(
            encoding="utf-8"
        )
        ui = (docs_root / "qa-11x" / "repos" / "qa-11x-ui.md").read_text(
            encoding="utf-8"
        )
        sov = (docs_root / "integration" / "local-sovereignty.md").read_text(
            encoding="utf-8"
        )
        map_doc = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )

        assert "Git / npm (`@sinfallas/qa-11x-bench`)" not in eco
        assert "summary --results-dir" in bench
        assert "MSI >= 80%" in bench
        assert "--cosign-artifact" in ci_ad
        assert "COMPLIANCE_SIGNING_KEY" in comp
        assert "--require-signature" in comp
        assert "`18`" in lab
        assert "/mcp/skills/" in web
        assert "upstream-snapshot.json" in web
        assert "verify-cosign" in fleet
        assert "MSI >= 80%" in hub
        assert "preview-ui.sh" in ui
        assert "qa-11x-website`, `ops-11x-website`" in sov
        assert '"qa-11x-ui"' in map_doc


def test_req_028_ops_mikrotik_proxmox_docs_sync_parity() -> None:
    """Ops-11X (incl. mcp-ops-11x@1.1.1), MikroTik MCP v2.0.0 & Proxmox MCP v1.1.0 sync parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        mk_idx = (docs_root / "mikrotik-mcp" / "index.md").read_text(encoding="utf-8")
        mk_cis = (docs_root / "mikrotik-mcp" / "cis-cve-and-drift.md").read_text(
            encoding="utf-8"
        )
        mk_tools = (docs_root / "mikrotik-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        mk_http = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        px_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        ops_eng = (docs_root / "ops-11x" / "engine-and-rules.md").read_text(
            encoding="utf-8"
        )
        ops_sec = (docs_root / "ops-11x" / "security-and-dr.md").read_text(
            encoding="utf-8"
        )
        ops_q = (docs_root / "ops-11x" / "quickstart.md").read_text(encoding="utf-8")
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        mcp_ops = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")

        assert "io.github.tecno-consultores/mcp-mikrotik-rest" in mk_idx
        assert "io.github.tecno-consultores/mcp-mikrotik-rest" in mcp_idx
        assert "io.github.tecno-consultores/mcp-ops-11x" in mcp_idx
        assert "manual_only_directives" in mk_cis
        assert "force_overwrite_signed" in mk_cis
        assert "readOnlyHint: false" in mk_tools
        assert "unknown_poe_load_parents" in mk_tools
        assert "MCP_OTLP_HEADERS" in mk_http
        assert "print-config" in mk_http
        assert "PROXMOX_JWT_ISSUER" in px_dep
        assert "PROXMOX_PLAN_SIGNING_SECRET" in px_dep
        assert "GHCR" not in px_dep
        assert "`tofu`" not in px_cis
        assert "PBS-BAK-01..05" in px_cis
        assert "`16`" in px_tools
        assert "`14`" in px_tools
        assert "2375/2376" in ops_eng
        assert "OPS11X_DRIFT_ALLOW_PORTS" in ops_sec
        assert "OPS11X_COSIGN_PUBLIC_KEY" in ops_sec
        assert "bin.sha256sums" in ops_q
        assert "mcp-server/src/server.ts" in contracts
        assert "engine/__init__.py" in contracts
        assert "@sinfallas/mcp-ops-11x@latest" in eco
        assert "--dir ~/.gemini/skills/mcp-proxmox-rest" in eco
        assert "python3.15" in mcp_ops


def test_req_029_qa11x_ui_dual_install_and_multi_agent_parity() -> None:
    """@sinfallas/qa-11x-ui evergreen dual install methods and multi-agent setup EN/ES parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        ui = (docs_root / "qa-11x" / "repos" / "qa-11x-ui.md").read_text(
            encoding="utf-8"
        )
        eco_map = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )

        assert "@sinfallas/qa-11x-ui@latest" in ui
        assert "@sinfallas/qa-11x-ui@1.1.2" not in ui
        assert "@sinfallas/qa-11x-ui@1.1.1" not in ui
        assert "MAX_JSON_DEPTH = 128" in ui
        assert "$HOME/.local/lib/qa-11x-ui" in ui
        assert ".antigravity-plugin/plugin.json" in ui
        assert "QA11X_WORKSPACE_ROOTS" in ui
        assert "open_qa11x_studio" in ui
        assert "claude mcp add" in ui
        assert "[mcp_servers.qa-11x-ui]" in ui
        assert "gemini mcp add" in ui
        assert "context_servers" in ui
        assert '"type": "local"' in ui
        assert '"QA11X_WORKSPACE_ROOTS"' in eco_map
        assert "--workspace" not in eco_map
        assert "qa-11x-ui.md#" in eco_map


def test_req_030_proxmox_mcp_v120_docs_grounding_and_qa11x_parity() -> None:
    """Proxmox MCP (28 tools, docs grounding, OSHP, /metrics, QA-11X) evergreen EN/ES parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        p_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        p_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        p_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")

        assert "`177`" in home
        assert "`177`" in mcp_idx
        assert "`177`" in dl
        assert "@sinfallas/mcp-proxmox-rest" in mcp_idx
        assert "@sinfallas/mcp-proxmox-rest" in p_idx
        assert "proxmox_search_docs" in p_idx
        assert "proxmox_get_doc_topic" in p_idx
        assert "proxmox_search_docs" in p_tools
        assert "proxmox_get_doc_topic" in p_tools
        assert "apidoc.js" in p_tools
        assert "source: 'local_node'" in p_tools
        assert "`30`" in p_tools
        assert "`16`" in p_tools
        assert "`13`" in p_tools
        assert "`10`" in p_tools
        assert "`14`" in p_tools
        assert "Strict-Transport-Security" in p_dep
        assert "GET /metrics" in p_dep
        assert "mcp_proxmox_http_requests_total" in p_dep
        assert "docs_reachable" in p_dep
        assert ">= 80%" in p_dep
        assert "docker-compose.chaos.yml" in p_dep
        assert "@sinfallas/mcp-proxmox-rest@latest" in eco
        assert "@sinfallas/mcp-proxmox-rest@1.1.0" not in eco
        assert "`177`" in eco


def test_req_031_to_req_036_hostgrid_onboarding_and_compact_llms() -> None:
    """REQ-031, REQ-032, REQ-033, REQ-034, REQ-035, REQ-036: HostGrid v0.3.0 EN/ES, compact llms.txt, 6 MCPs (96 tools), and fail-closed guards."""
    hostgrid_pages = (
        "hostgrid/index.md",
        "hostgrid/architecture-and-topologies.md",
        "hostgrid/patching-and-governance.md",
        "hostgrid/security-and-mcp.md",
        "hostgrid/quickstart-and-deployment.md",
    )
    for cfg_path in (ZENSICAL_TOML, ZENSICAL_ES_TOML):
        cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))["project"]
        assert "HostGrid" in cfg["site_description"]
        assert len(cfg["nav"]) == 6

    for docs_root, portal_url in (
        (DOCS_ROOT, "https://ops-11x.tecnoconsultores.net/hostgrid"),
        (DOCS_ES_ROOT, "https://ops-11x.tecnoconsultores.net/es/hostgrid"),
    ):
        for rel in hostgrid_pages:
            assert (docs_root / rel).is_file(), f"Missing HostGrid page: {rel}"

        hg_idx = (docs_root / "hostgrid" / "index.md").read_text(encoding="utf-8")
        hg_arch = (docs_root / "hostgrid" / "architecture-and-topologies.md").read_text(
            encoding="utf-8"
        )
        hg_patch = (docs_root / "hostgrid" / "patching-and-governance.md").read_text(
            encoding="utf-8"
        )
        hg_sec = (docs_root / "hostgrid" / "security-and-mcp.md").read_text(
            encoding="utf-8"
        )
        hg_qs = (docs_root / "hostgrid" / "quickstart-and-deployment.md").read_text(
            encoding="utf-8"
        )
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        ops_idx = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")

        assert portal_url in hg_idx
        assert portal_url in home
        assert "GPL-3.0-only" in hg_idx
        assert "https://github.com/tecno-consultores/HostGrid/releases/latest" in hg_idx
        assert "sinfallas/hostgrid-server" in hg_idx
        assert "22/22" in hg_idx
        assert "22/22" in hg_arch
        assert "19/19" not in hg_arch
        assert "0008_v030_pg_rate_limit" in hg_arch
        assert "SaveRollbackCacheWithPrefetch" in hg_patch
        assert "make test-patching-real" in hg_patch
        assert "trg_audit_logs_worm_immutable" in hg_sec
        assert "hostgrid-mcp" in hg_sec
        assert "propose_patch_plan" in hg_sec
        assert "HOSTGRID_MCP_TOKEN" in hg_sec
        assert "sinfallas/hostgrid-server@sha256:<DIGEST>" in hg_qs
        assert "hostgrid-agent <version>" in hg_qs
        assert "make qa-perf-fleet" in hg_qs
        assert "../hostgrid/index.md" in ops_idx
        assert "hostgrid-mcp" in mcp_idx
        assert '"hostgrid-mcp"' in eco
        assert "HOSTGRID_MCP_TOKEN" in eco
        assert "hostgrid/index.md" in dl

    llms_mod = _load_script_module("generate_llms_txt_req033", LLMS_SCRIPT)
    assert llms_mod._can_compact_direct(
        [
            llms_mod.NavPage("Ops-11X", "", "A", "ops-11x/index.md"),
            llms_mod.NavPage("Ops-11X", "", "B", "ops-11x/quickstart.md"),
        ]
    )
    assert not llms_mod._can_compact_direct(
        [
            llms_mod.NavPage("Overview", "", "Home", "index.md"),
            llms_mod.NavPage("Overview", "", "Downloads", "downloads.md"),
        ]
    )

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "https://docs-11x.tecnoconsultores.net/hostgrid/" in llms_txt
    assert "`quickstart-and-deployment`" in llms_txt


def test_req_037_to_req_041_nginx_proxy_manager_mcp_onboarding() -> None:
    """REQ-037, REQ-038, REQ-039, REQ-040, REQ-041: NPM MCP v1.0.0 EN/ES inside Ops-11X, 7 MCPs (135 tools), exports & llms.txt <= 4096 B."""
    npm_pages = (
        "nginx-proxy-manager-mcp/index.md",
        "nginx-proxy-manager-mcp/tools-and-profiles.md",
        "nginx-proxy-manager-mcp/guardrails-secops-and-docs.md",
        "nginx-proxy-manager-mcp/setup-http-and-cli.md",
    )
    for cfg_path in (ZENSICAL_TOML, ZENSICAL_ES_TOML):
        cfg = tomllib.loads(cfg_path.read_text(encoding="utf-8"))["project"]
        assert "Nginx Proxy Manager MCP" in cfg["site_description"]
        assert len(cfg["nav"]) == 6

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        for rel in npm_pages:
            assert (docs_root / rel).is_file(), f"Missing NPM MCP page: {rel}"

        npm_idx = (docs_root / "nginx-proxy-manager-mcp" / "index.md").read_text(
            encoding="utf-8"
        )
        npm_tools = (
            docs_root / "nginx-proxy-manager-mcp" / "tools-and-profiles.md"
        ).read_text(encoding="utf-8")
        npm_sec = (
            docs_root / "nginx-proxy-manager-mcp" / "guardrails-secops-and-docs.md"
        ).read_text(encoding="utf-8")
        npm_cli = (
            docs_root / "nginx-proxy-manager-mcp" / "setup-http-and-cli.md"
        ).read_text(encoding="utf-8")
        home = (docs_root / "index.md").read_text(encoding="utf-8")
        ops_idx = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        playbook = (docs_root / "mcp" / "agent-playbook.md").read_text(encoding="utf-8")
        int_idx = (docs_root / "integration" / "index.md").read_text(encoding="utf-8")
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        hg_sec = (docs_root / "hostgrid" / "security-and-mcp.md").read_text(
            encoding="utf-8"
        )
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")

        assert "@sinfallas/mcp-nginx-proxy-manager" in npm_idx
        assert "io.github.tecno-consultores/mcp-nginx-proxy-manager" in npm_idx
        assert (
            "https://github.com/tecno-consultores/mcp-nginx-proxy-manager/releases/latest"
            in npm_idx
        )
        assert "sre-ro" in npm_tools
        assert "proxy-ops" in npm_tools
        assert "tls-ops" in npm_tools
        assert "npm_plan_destructive_change" in npm_tools
        assert "npm://skill/npm-operator" in npm_tools
        assert "sop_npm_docs_grounding" in npm_tools
        assert "NPM-SEC-001" in npm_sec
        assert "NPM-SEC-020" in npm_sec
        assert "npm_export_compliance_sarif" in npm_sec
        assert "nginxproxymanager.com" in npm_sec
        assert "MCP_HTTP_TOKEN" in npm_cli
        assert "npm_certificate_expiry_timestamp_seconds" in npm_cli
        assert "init-inventory" in npm_cli
        assert "nginx-proxy-manager-mcp/index.md" in home
        assert "`177`" in home
        assert "../nginx-proxy-manager-mcp/index.md" in ops_idx
        assert "@sinfallas/mcp-nginx-proxy-manager" in mcp_idx
        assert "`177`" in mcp_idx
        assert "../nginx-proxy-manager-mcp/index.md" in playbook
        assert "npm_export_compliance_sarif" in int_idx
        assert '"nginx-proxy-manager"' in eco
        assert "@sinfallas/mcp-nginx-proxy-manager@latest" in eco
        assert "`177`" in hg_sec
        assert "nginx-proxy-manager-mcp/index.md" in dl

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "https://docs-11x.tecnoconsultores.net/nginx-proxy-manager-mcp/" in llms_txt
    assert "`setup-http-and-cli`" in llms_txt


def test_req_042_qa11x_17_env_matrix_and_14_testing_categories_parity() -> None:
    """QA-11X 17-environment testing tools matrix and detailed 14-category guide exist EN/ES."""
    environments = (
        "(`python/`)",
        "(`fastapi/`)",
        "(`node-backend/`)",
        "(`vue3/`)",
        "(`react-frontend/`)",
        "(`php/`)",
        "(`bash-scripts/`)",
        "(`mobile-appium/`)",
        "(`ai-evals/`)",
        "(`vibe-rescue/`)",
        "(`dotnet/`)",
        "(`java/`)",
        "(`go/`)",
        "(`flutter/`)",
        "(`rust/`)",
        "(`architecture/`)",
        "(`mcp-server/`)",
    )
    categories_en = (
        "Linting / Formatting",
        "Unit Tests / Mocking",
        "Coverage",
        "Dependency Audit",
        "Static Security (SAST)",
        "Mutation",
        "BDD / Black-Box",
        "Concurrency / Stress",
        "Profiling / Complexity",
        "DAST (Dynamic)",
        "Chaos Engineering",
        "Observability (Metrics)",
        "IaC / Docker Audit",
        "Local Git Hooks",
    )
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        bp = (docs_root / "qa-11x" / "blueprints.md").read_text(encoding="utf-8")
        pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        for env_marker in environments:
            assert env_marker in bp, f"Missing {env_marker} in {docs_root}"
        for category in categories_en:
            assert category in bp, f"Missing {category} in {docs_root}"
        assert "blueprints.md#3-" in pyr
        assert "blueprints.md#4-" in pyr


def test_req_043_ops11x_hardening_releases_and_5_ground_truth_labs_parity() -> None:
    """Ops-11X v1.1.2, HostGrid v0.3.2, Proxmox v1.2.1, MikroTik v2.0.1, mygit v2.5.2 & 5 labs synced EN/ES."""
    labs = (
        "mcp-proxmox-lab",
        "mcp-mikrotik-lab",
        "ops-11x-lab",
        "hostgrid-lab",
        "mygit-lab",
    )
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")
        eco = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        qa_lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        ops_sec = (docs_root / "ops-11x" / "security-and-dr.md").read_text(
            encoding="utf-8"
        )
        hg_sec = (docs_root / "hostgrid" / "security-and-mcp.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        mk_http = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        mg_sec = (docs_root / "mygit" / "reference" / "testing-security.md").read_text(
            encoding="utf-8"
        )

        for lab_name in labs:
            assert lab_name in dl
            assert lab_name in eco
            assert lab_name in qa_lab
        assert "OPS11X_REQUIRE_HMAC=true" in ops_sec
        assert "--dr-receipt" in ops_sec
        assert "HOSTGRID_AUDIT_HMAC_KEY" in hg_sec
        assert "NOSUPERUSER NOBYPASSRLS" in hg_sec
        assert "not addr.is_global" in hg_sec
        assert "OidcJwksVerifier" in px_dep
        assert "O_NOFOLLOW" in px_dep
        assert "isHostPermittedForBind" in mk_http
        assert "undici" in mk_http
        assert "MSI >= 80" in mg_sec
        assert "_PinnedHTTP(S)Connection" in mg_sec
        assert "npm_" in mg_sec


def test_req_044_ecosystem_docs_and_governance_enrichment_parity() -> None:
    """New troubleshooting, secure-coding, governance/license pages and 22-repo parity (EN + ES)."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        dt = (docs_root / "qa-11x" / "docker-troubleshooting.md").read_text(
            encoding="utf-8"
        )
        sc = (docs_root / "qa-11x" / "secure-coding-and-best-practices.md").read_text(
            encoding="utf-8"
        )
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")
        qs = (docs_root / "qa-11x" / "quickstart.md").read_text(encoding="utf-8")
        ci = (docs_root / "qa-11x" / "repos" / "qa-11x-ci-adapters.md").read_text(
            encoding="utf-8"
        )
        pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        pb = (docs_root / "mcp" / "agent-playbook.md").read_text(encoding="utf-8")
        ops_bp = (docs_root / "ops-11x" / "blueprints.md").read_text(encoding="utf-8")
        ops_idx = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        mk_idx = (docs_root / "mikrotik-mcp" / "index.md").read_text(encoding="utf-8")
        mk_cli = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        mg_cmd = (docs_root / "mygit" / "reference" / "commands.md").read_text(
            encoding="utf-8"
        )
        mg_sec = (docs_root / "mygit" / "reference" / "testing-security.md").read_text(
            encoding="utf-8"
        )

        assert "exit_code=75" in dt
        assert "ERR_PNPM_PACKAGE_MANAGER_CREATE_SLOT_DIR" in dt
        assert "99-unmanaged-docker.conf" in dt
        assert "verify_diff_coverage.py" in sc
        assert "QA-GIT-MODE-01" in sc
        assert "AESGCM" in sc
        assert "GPL-3.0-only" in gov
        assert "GPL-2.0-only" in gov
        assert "soporte@tecnoconsultores.net" in gov
        assert "ADR-0003" in gov
        assert "qa-11x-pr-check" in qs
        assert "--scan-workspaces" in qs
        assert "CodeAnalysisLogs" in ci
        assert "ARCHITECTURE_C4.md" in pyr
        assert "06-dockerfile-tofu-and-drift-ssrf-trap" in lab
        assert "07-socketless-chaos-proxy-and-ha-contracts" in lab
        assert "compact_context_11x.py" in pb
        assert "agent-card.json" in pb
        assert "kilo-code" in pb
        assert "client-topology.yaml" in ops_bp
        assert "Gitleaks" in ops_bp
        assert "ops-11x-website" in ops_idx
        assert "MIKROTIK_HOST" in mk_idx
        assert "live-chr-suite.mjs" in mk_cli
        assert "playwright-core" in mk_cli
        assert "PVE-ZERO-SSH-01" in px_idx
        assert "EXIT_GUARDRAIL" in px_dep
        assert "MyGitError.hint" in mg_cmd
        assert "PEP 639" in mg_sec


def test_req_045_to_req_048_evergreen_docs_policy_and_guard() -> None:
    """REQ-045, REQ-046, REQ-047, REQ-048: DOCS-VAL-EVERGREEN blocks volatile pins/digests/SHAs with zero false positives."""
    from scripts.evergreen_rules import check_evergreen_markdown
    from scripts.export_renderer import VOLUMES

    agents_md = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "DOCS-VAL-EVERGREEN" in agents_md
    assert "Evergreen Documentation Policy" in agents_md

    for vol in VOLUMES:
        assert not re.search(r"\bv\d+\.\d+\.\d+\b", vol.subtitle_en)
        assert not re.search(r"\bv\d+\.\d+\.\d+\b", vol.subtitle_es)

    bad_samples = (
        "Image: `sinfallas/hostgrid-server@sha256:b79217d83fe82dda8b364f7caec509702f7b0366c1166c7df8156e31d32fb0cb`",
        "Bare hash: `60b980cb5f9d1010933dd7417171a8efce1c4b404b3045aeed453c07388ae9e8`",
        "Install `npx -y @sinfallas/mcp-qa-11x@3.24.1`",
        "Run `sinfallas/base-ops-11x:1.1.2`",
        "Download [Release](https://github.com/tecno-consultores/HostGrid/releases/tag/v0.3.2)",
        "Tagged at `main @ 5ef1d44`",
        "See `HostGrid` (`v0.3.2`) for details",
        "Green CI: https://github.com/tecno-consultores/HostGrid/actions/runs/51206974269",
    )
    for sample in bad_samples:
        findings = check_evergreen_markdown(sample, "en/sample.md")
        assert findings, f"Expected DOCS-VAL-EVERGREEN finding for: {sample}"
        assert all(f.code == "DOCS-VAL-EVERGREEN" for f in findings)

    good_sample = (
        "Use `npx -y @sinfallas/mcp-qa-11x@latest`, `uv tool install mygit-cli`, "
        "`sinfallas/base-python-uv:3.15@sha256:<DIGEST>`, `contracts/v1.1.0-freeze.json`, "
        "SARIF 2.1.0, NIST OSCAL v1.1.3, DISA STIG V6R5, and "
        "https://github.com/tecno-consultores/HostGrid/releases/latest."
    )
    assert check_evergreen_markdown(good_sample, "en/good.md") == []


def test_req_049_to_req_052_development_and_laboratories_section() -> None:
    """REQ-049, REQ-050, REQ-051, REQ-052: Dedicated Development/Desarrollo section, 3-layer labs, export volume, and evergreen safety."""
    import tomllib

    from scripts import export_renderer as renderer

    en_nav = tomllib.loads(ZENSICAL_TOML.read_text(encoding="utf-8"))["project"]["nav"]
    es_nav = tomllib.loads(ZENSICAL_ES_TOML.read_text(encoding="utf-8"))["project"][
        "nav"
    ]
    assert "Development" in en_nav[-2]
    assert "Desarrollo" in es_nav[-2]
    assert en_nav[-1] == {"Downloads": "downloads.md"}
    assert es_nav[-1] == {"Descargas": "downloads.md"}

    dev_pages = (
        "development/index.md",
        "development/workflow-and-sdd.md",
        "development/laboratories.md",
        "development/releases-and-publishing.md",
        "development/docs-11x-maintenance.md",
    )
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        for rel in dev_pages:
            raw = (docs_root / rel).read_text(encoding="utf-8")
            assert renderer.check_export_safety(raw, rel) == []

        dev_idx = (docs_root / "development" / "index.md").read_text(encoding="utf-8")
        dev_wf = (docs_root / "development" / "workflow-and-sdd.md").read_text(
            encoding="utf-8"
        )
        dev_lab = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        dev_rel = (docs_root / "development" / "releases-and-publishing.md").read_text(
            encoding="utf-8"
        )
        dev_mnt = (docs_root / "development" / "docs-11x-maintenance.md").read_text(
            encoding="utf-8"
        )
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")
        hg_qs = (docs_root / "hostgrid" / "quickstart-and-deployment.md").read_text(
            encoding="utf-8"
        )

        assert "ops-11x-ecosystem" in dev_idx
        assert "qa-11x-ecosystem" in dev_idx
        assert "GPL-3.0-only" in dev_idx
        assert "GPL-2.0-only" in dev_idx
        assert "session_flight_recorder" in dev_wf
        assert "verify_spec_conformance.py" in dev_wf
        assert "mygit wt" in dev_wf
        for marker in (
            "LAB_UPSTREAM_DIR",
            "QA11X_UPSTREAM_DIR",
            "SANDBOX_DIR",
            "chaos-proxy",
            "QA-LAB-11X-STD",
            "run-ops-lab.sh",
            "run-image-lab.sh",
            "run-docs-lab.sh",
            "live-chr-suite.mjs",
        ):
            assert marker in dev_lab
        assert "`G1`" in dev_rel
        assert "`G5`" in dev_rel
        assert "DOCS-VAL-EVERGREEN" in dev_mnt
        assert "ops-11x-ecosystem" in gov
        assert "hostgrid-lab" in gov
        assert "mygit-lab" in gov
        assert "v1.0.0" not in hg_qs

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "## Development" in llms_txt
    assert "https://docs-11x.tecnoconsultores.net/development/" in llms_txt


def test_proxmox_safe_mode_v2_ops_ecosystem_and_qa11x_evergreen_parity() -> None:
    """Proxmox Safe Mode v2 + ADRs 0001..0008, ops-11x-ecosystem CALM/roadmap, and QA-11X CALM/L04 parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")
        dev_idx = (docs_root / "development" / "index.md").read_text(encoding="utf-8")
        ops_idx = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        qa_sec = (docs_root / "qa-11x" / "security.md").read_text(encoding="utf-8")
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in px_idx
            for tok in ("0001..0009", "maxCachedSessions: 0", "PROXMOX_UID")
        )
        assert all(
            tok in px_tools
            for tok in (
                "PlanStore",
                "elicitInput",
                "PROXMOX_STDIO_SCOPES",
                "PROXMOX_TASK_TIMEOUT_MS",
                "UPID_TIMEOUT",
                "toolSchemas.ts",
            )
        )
        assert all(
            tok in px_cis
            for tok in (
                "NOT_APPLICABLE",
                "collectorEndpoints.ts",
                "PROXMOX_NVD_ENABLED=false",
            )
        )
        assert "(`uptime`, `cpu`," not in px_cis
        assert all(
            tok in px_dep
            for tok in (
                "PROXMOX_UID",
                "ROLE_MAX_SCOPES",
                "PROXMOX_EXPORT_DIR",
                "mcp_proxmox_audit_errors_total",
                "--force",
                "faultProxy.int.test.ts",
            )
        )
        assert "EXIT_RUNTIME" not in px_dep
        assert all(
            tok in gov
            for tok in (
                "21 ADRs",
                "ADR-0007",
                "ADR-0008",
                "ADR-0009",
                "ops-11x-ecosystem",
            )
        )
        assert "ops-11x-ecosystem.calm.json" in dev_idx
        assert "../development/index.md" in ops_idx
        assert "isDocsOnlyControlPlaneRepo" in qa_sec
        assert "isPlainDtoOnlyModelFile" in qa_core


def test_mcp_ssrf_update_check_and_safe_upgrade_evergreen_parity() -> None:
    """SSRF-guarded doctor --live update_check & safe _npx upgrade CLI parity across 5 MCPs (EN/ES)."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        mk_cli = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        npm_cli = (
            docs_root / "nginx-proxy-manager-mcp" / "setup-http-and-cli.md"
        ).read_text(encoding="utf-8")
        ops_mcp = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")
        qa_ui = (docs_root / "qa-11x" / "repos" / "qa-11x-ui.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in px_dep
            for tok in (
                "assertAllowedNpmRegistryUrl",
                "https://registry.npmjs.org/@sinfallas/mcp-proxmox-rest/latest",
                "inventory_status",
                "skipped_offline",
                "PROXMOX_OFFLINE=true",
            )
        )
        assert all(
            tok in mk_cli
            for tok in (
                "assertAllowedNpmRegistryUrl",
                "https://registry.npmjs.org/@sinfallas/mcp-mikrotik-rest/latest",
                "update_check",
                "MIKROTIK_OFFLINE=true",
            )
        )
        assert all(
            tok in npm_cli
            for tok in (
                "assertAllowedNpmRegistryUrl",
                "https://registry.npmjs.org/@sinfallas/mcp-nginx-proxy-manager/latest",
                "reload_notice",
                "NPM_OFFLINE=true",
            )
        )
        assert all(
            tok in ops_mcp
            for tok in (
                "https://registry.npmjs.org/@sinfallas/mcp-ops-11x/latest",
                "https://pypi.org/pypi/ops-11x/json",
                "OPS11X_OFFLINE=true",
                "uv tool upgrade ops-11x",
                "reload_notice",
            )
        )
        assert all(
            tok in qa_ui
            for tok in (
                "qa-11x-ui doctor --live",
                "qa-11x-ui upgrade --dry-run --json",
                "https://registry.npmjs.org/@sinfallas/qa-11x-ui/latest",
                "safeNpmRegistryFetch",
                "QA_OFFLINE=1",
                ".antigravity-plugin",
            )
        )


def test_req_053_to_req_056_project_aligned_nav_and_myapt_onboarding() -> None:
    """REQ-053, REQ-054, REQ-055, REQ-056: Project-aligned 6-tab nav (mygit+MCPs), myapt+myapt-lab EN/ES parity, evergreen guard, and llms.txt <= 4096 B."""
    from scripts.evergreen_rules import check_evergreen_markdown

    llms_mod = _load_script_module("generate_llms_txt_req053", LLMS_SCRIPT)

    for cfg_path, int_key in (
        (ZENSICAL_TOML, "QA↔Ops Integration"),
        (ZENSICAL_ES_TOML, "Integración QA↔Ops"),
    ):
        project = tomllib.loads(cfg_path.read_text(encoding="utf-8"))["project"]
        assert "myapt CLI" in project["site_description"]
        nav = project["nav"]
        assert len(nav) == 6
        top_keys = [next(iter(entry)) for entry in nav]
        assert "MCP & AI Agents" not in top_keys
        assert "MCP & Agentes IA" not in top_keys
        assert "mygit CLI" not in top_keys

        pages = llms_mod._flatten_nav(nav)
        by_path = {p.rel_path: p.section for p in pages}
        assert by_path["mcp/qa-11x-tools.md"] == "QA-11X"
        assert by_path["mcp/skills/index.md"] == "QA-11X"
        assert by_path["mcp/ops-11x-tools.md"] == "Ops-11X"
        assert by_path["proxmox-mcp/index.md"] == "Ops-11X"
        assert by_path["mikrotik-mcp/index.md"] == "Ops-11X"
        assert by_path["nginx-proxy-manager-mcp/index.md"] == "Ops-11X"
        assert by_path["hostgrid/index.md"] == "Ops-11X"
        assert by_path["mygit/index.md"] == "Ops-11X"
        assert by_path["myapt/index.md"] == "Ops-11X"
        assert by_path["myapt/commands.md"] == "Ops-11X"
        assert by_path["mcp/index.md"] == int_key
        assert by_path["mcp/agent-playbook.md"] == int_key

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        myapt_idx = (docs_root / "myapt" / "index.md").read_text(encoding="utf-8")
        myapt_cmd = (docs_root / "myapt" / "commands.md").read_text(encoding="utf-8")
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        hg_patch = (docs_root / "hostgrid" / "patching-and-governance.md").read_text(
            encoding="utf-8"
        )
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")

        assert "ppa:sinfallas/stuff" in myapt_idx
        assert "dependencies = []" in myapt_idx
        assert "OpenPGP v4" in myapt_idx
        assert "myapt-lab" in myapt_idx
        assert "MYAPT_JSON=1" in myapt_cmd
        assert "MYAPT_READ_ONLY=1" in myapt_cmd
        assert "/etc/hostgrid/agent.json" in myapt_cmd
        assert "propose_patch_plan" in myapt_cmd
        assert "agent-init" in myapt_cmd
        assert "/etc/hostgrid/agent.json" in contracts
        assert "/etc/apt/keyrings/myapt-*.asc" in contracts
        assert "/etc/hostgrid/agent.json" in hg_patch
        assert "myapt-lab" in labs
        assert "myapt" in pkg
        assert "myapt/index.md" in dl

    assert check_evergreen_markdown("Install `myapt v0.1.0` now", "en/bad.md")
    assert check_evergreen_markdown("Run `myapt-lab v0.1.0`", "en/bad.md")

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "## MCP & AI Agents" not in llms_txt
    assert "## mygit CLI" not in llms_txt
    assert "https://docs-11x.tecnoconsultores.net/myapt/" in llms_txt
    assert "https://docs-11x.tecnoconsultores.net/mygit/" in llms_txt
    assert "https://docs-11x.tecnoconsultores.net/mcp/" in llms_txt


def test_ops11x_wave3_simplified_hybrid_stack_en_es_parity() -> None:
    """Ops-11X Wave 3 (no Ansible/Semaphore/bpg/proxmox, 29 PVE + 9 Ops MCP, DEB822) EN/ES parity."""
    fingerprint = "6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2"
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        ops_idx = (docs_root / "ops-11x" / "index.md").read_text(encoding="utf-8")
        ops_q = (docs_root / "ops-11x" / "quickstart.md").read_text(encoding="utf-8")
        ops_bp = (docs_root / "ops-11x" / "blueprints.md").read_text(encoding="utf-8")
        ops_sec = (docs_root / "ops-11x" / "security-and-dr.md").read_text(
            encoding="utf-8"
        )
        ops_eng = (docs_root / "ops-11x" / "engine-and-rules.md").read_text(
            encoding="utf-8"
        )
        ops_pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        mcp_ops = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        e2e = (docs_root / "integration" / "end-to-end-flow.md").read_text(
            encoding="utf-8"
        )
        mygit_inst = (
            docs_root / "mygit" / "getting-started" / "installation.md"
        ).read_text(encoding="utf-8")
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )

        assert "contracts/v2.0.0-freeze.json" in ops_idx
        assert "verify-deploy" in ops_idx
        assert "verify-deploy" in ops_q
        assert fingerprint in ops_q
        assert "blueprints/github-cd-workflows/" in ops_bp
        assert "--ci-mode standalone" in ops_bp
        assert "ops-11x-restic-backup" in ops_sec
        assert "verify_live_deployment" in ops_sec
        assert "contracts/v2.0.0-freeze.json" in ops_eng
        assert 'schema_version: "2.0"' in ops_bp
        assert "ops-11x-host-init" in ops_pkg
        assert "ops-11x-runner-register" in ops_pkg
        assert "docker-model-plugin" in ops_pkg
        assert "cagent" in ops_pkg
        assert "docker-sbx" in ops_pkg
        assert fingerprint in ops_pkg
        assert "verify_live_deployment" in mcp_ops
        assert "9/9" in mcp_ops
        assert "proxmox_provision_guest" in px_idx
        assert "proxmox_provision_guest" in px_tools
        assert "require_docker_features" in px_tools
        assert "manual_next_step" in px_tools
        assert "proxmox_provision_guest" in px_dep
        assert "contracts/v2.0.0-freeze.json" in contracts
        assert "verify_live_deployment" in e2e
        assert fingerprint in mygit_inst
        assert "proxmox_provision_guest" in labs
        assert "verify-deploy" in labs


def test_qa11x_backlog_wave_and_dockerhub_mcp_en_es_parity() -> None:
    """QA-11X Post-Wave-6 backlog features and Docker Hub MCP (36 tools) + mcp-dockerhub-lab EN/ES parity."""
    from scripts.evergreen_rules import check_evergreen_markdown

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )
        qa_ui = (docs_root / "qa-11x" / "repos" / "qa-11x-ui.md").read_text(
            encoding="utf-8"
        )
        qa_lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        qa_bench = (docs_root / "qa-11x" / "repos" / "qa-11x-bench.md").read_text(
            encoding="utf-8"
        )
        qa_ci = (docs_root / "qa-11x" / "repos" / "qa-11x-ci-adapters.md").read_text(
            encoding="utf-8"
        )
        qa_fs = (docs_root / "qa-11x" / "repos" / "qa-11x-fleet-sync.md").read_text(
            encoding="utf-8"
        )
        qa_hub = (docs_root / "qa-11x" / "repos" / "qa-11x-hub.md").read_text(
            encoding="utf-8"
        )
        qa_eco = (docs_root / "qa-11x" / "repos" / "qa-11x-ecosystem.md").read_text(
            encoding="utf-8"
        )
        dh_idx = (docs_root / "dockerhub-mcp" / "index.md").read_text(encoding="utf-8")
        dh_tools = (docs_root / "dockerhub-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        dh_sec = (
            docs_root / "dockerhub-mcp" / "guardrails-secops-and-ops11x.md"
        ).read_text(encoding="utf-8")
        dh_cli = (docs_root / "dockerhub-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")

        assert "MAX_CODE_FLOWS=5" in qa_core
        assert "SarifPanel.vue" in qa_ui
        assert "--export-inspect-jsonl" in qa_lab
        assert "--prng pcg32" in qa_lab
        assert '"gemini"' in qa_bench
        assert "15.2.5" in qa_ci
        assert "jenkins/Jenkinsfile.qa-11x" in qa_ci
        assert "circleci/qa-11x-gate.yml" in qa_ci
        assert "buildkite/qa-11x-gate.yml" in qa_ci
        assert "audit-sources" in qa_fs
        assert "--offline-trivy-db" in qa_fs
        assert "--report-md" in qa_fs
        assert "qa-11x-hub-ingest" in qa_hub
        assert "ecosystem-status.py" in qa_eco
        assert "RETIRED_ENDPOINT_FORBIDDEN" in dh_idx
        assert "mcp-dockerhub-lab" in dh_idx
        assert "hub_prune_tags_plan" in dh_tools
        assert "dockerhub://guardrails" in dh_tools
        assert "hub_verify_ops11x_digest" in dh_sec
        assert "HUB-SEC-001..016" in dh_sec
        assert "DOCKERHUB_ALLOW_REPO_DELETE" in dh_sec
        assert "serve --transport http" in dh_cli
        assert "mcp-dockerhub-lab" in labs
        assert "@sinfallas/mcp-dockerhub-rest" in mcp_idx
        assert "`177`" in mcp_idx

    assert check_evergreen_markdown("Install `Docker Hub MCP v1.0.0`", "en/bad.md")
    assert check_evergreen_markdown("Run `mcp-dockerhub-lab v1.0.0`", "en/bad.md")

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "https://docs-11x.tecnoconsultores.net/dockerhub-mcp/" in llms_txt


def test_qa11x_iac_stack_and_polyglot_frameworks_kotlin_en_es_parity() -> None:
    """QA-11X IaC stack #16 (OpenTofu/Terraform), 42-rule OpenGrep HCL, Level-1 frameworks & Kotlin JVM EN/ES parity."""
    from scripts.evergreen_rules import check_evergreen_markdown

    for cfg_path, nav_label in (
        (ZENSICAL_TOML, "Polyglot Blueprints (16 Stacks)"),
        (ZENSICAL_ES_TOML, "Blueprints Políglotas (16 Stacks)"),
    ):
        assert nav_label in cfg_path.read_text(encoding="utf-8")

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        bp = (docs_root / "qa-11x" / "blueprints.md").read_text(encoding="utf-8")
        pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        qs = (docs_root / "qa-11x" / "quickstart.md").read_text(encoding="utf-8")
        w45 = (docs_root / "qa-11x" / "wave4-5-features.md").read_text(encoding="utf-8")
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )
        qa_fs = (docs_root / "qa-11x" / "repos" / "qa-11x-fleet-sync.md").read_text(
            encoding="utf-8"
        )
        qa_lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        qa_eco = (docs_root / "qa-11x" / "repos" / "qa-11x-ecosystem.md").read_text(
            encoding="utf-8"
        )
        tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        arch_skill = (docs_root / "mcp" / "skills" / "qa-11x-architect.md").read_text(
            encoding="utf-8"
        )
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in bp
            for tok in (
                "347",
                "sinfallas/base-opentofu:1.13",
                "sinfallas/base-terraform:1.17",
                "IAC_ENGINE=opentofu\\|terraform",
                "19-stack-iac.md",
                "Litestar",
                "Astro",
                "TanStack Start",
                "Drizzle ORM",
                "TypeORM",
                "Blazor",
                "bUnit",
                "Quarkus",
                "Micronaut",
                "Ktor",
                "Kotlin JVM",
                "java/detekt.yml.example",
                "JetBrains Exposed",
                "42",
                "48",
            )
        )
        assert "16" in pyr
        assert "45" in pyr
        assert "01..25" in pyr
        assert "IAC_ENGINE=opentofu|terraform" in qs
        assert "Kotlin JVM" in qs
        assert "42" in w45
        assert "unrestricted-ingress-cidr" in w45
        assert "347" in qa_core
        assert "blueprint://iac/readme" in qa_core
        assert "07-polyglot-frameworks-and-kotlin-jvm" in qa_core
        assert "47" in qa_fs
        assert "opentofu-1.13" in qa_fs
        assert "terraform-1.17" in qa_fs
        assert "24-v326-polyglot-frameworks-and-kotlin-parity" in qa_lab
        assert "25-compliant-v326-polyglot-frameworks-and-kotlin" in qa_lab
        assert "img:base-opentofu" in qa_lab
        assert "img:base-terraform" in qa_lab
        assert "45" in qa_eco
        assert "47" in qa_eco
        assert "347" in qa_eco
        assert "blueprint://iac/readme" in tools
        assert ".react-router" in tools
        assert "19-stack-iac.md" in arch_skill
        assert "01..20.md" in arch_skill
        assert "347" in contracts
        assert "47" in contracts
        assert "01..25" in contracts
        assert "07-polyglot-frameworks-and-kotlin-jvm" in labs
        assert "45" in labs

    assert check_evergreen_markdown(
        "Use `sinfallas/base-sast-opengrep:2.2.0`", "en/bad.md"
    )
    assert check_evergreen_markdown("Aligned with `ops-11x v2.0.0`", "en/bad.md")


def test_qa11x_docker_images_catalog_en_es_parity() -> None:
    """Bilingual Standalone & QA-11X Docker Images Catalog (20 images + Poetry note) EN/ES parity."""
    assert (
        '"Docker Images (Standalone & QA-11X)" = "qa-11x/docker-images.md"'
        in ZENSICAL_TOML.read_text(encoding="utf-8")
    )
    assert (
        '"Imágenes Docker (Independientes y QA-11X)" = "qa-11x/docker-images.md"'
        in ZENSICAL_ES_TOML.read_text(encoding="utf-8")
    )

    expected_tokens = (
        "sinfallas/base-python-uv",
        "sinfallas/base-python-poetry",
        "sinfallas/base-node-ionic",
        "sinfallas/base-go",
        "sinfallas/base-rust",
        "sinfallas/base-java",
        "sinfallas/base-dotnet",
        "sinfallas/basephpcomposer",
        "sinfallas/base-bash-qa",
        "sinfallas/base-sast-opengrep",
        "sinfallas/karatelabs",
        "sinfallas/remote-graphify",
        "sinfallas/base-mobile-appium",
        "sinfallas/base-flutter",
        "sinfallas/flutter-debug",
        "sinfallas/flutter-builder",
        "sinfallas/base-opentofu",
        "sinfallas/base-terraform",
        "sinfallas/opentofu-all-in-one",
        "sinfallas/terraform-all-in-one",
        "sinfallas/base-ops-11x",
        "@sha256:<DIGEST>",
    )

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        catalog = (docs_root / "qa-11x" / "docker-images.md").read_text(
            encoding="utf-8"
        )
        assert all(tok in catalog for tok in expected_tokens)
        assert "`amd64`, `arm64`" in catalog
        assert "docker-images.md" in (docs_root / "qa-11x" / "index.md").read_text(
            encoding="utf-8"
        )
        assert "docker-images.md" in (docs_root / "qa-11x" / "blueprints.md").read_text(
            encoding="utf-8"
        )
        assert "docker-images.md" in (
            docs_root / "qa-11x" / "docker-troubleshooting.md"
        ).read_text(encoding="utf-8")

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "`docker-images`" in llms_txt


def test_proxmox_mcp_hardening_lxc_clone_and_ro_discovery_en_es_parity() -> None:
    """Proxmox MCP LXC template clone, dir/raw config-only fallback, plan_id hydration, RO summaries & ADR-0008 Stryker scope (EN/ES, evergreen)."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        p_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        p_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        p_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")
        e2e = (docs_root / "integration" / "end-to-end-flow.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in p_idx
            for tok in ("template_vmid", "plannedBody", "config-only", "cfg_*")
        )
        assert all(
            tok in p_tools
            for tok in (
                "memory.available",
                "template_vmid",
                "approve_privileged_lxc",
                "nesting=1",
                "keyctl=1",
                "swap_mb",
                "nameserver",
                "onboot",
                "description",
                "network.firewall",
                "plannedBody",
                'snapshot_fallback: "config_only_storage_unsupported"',
                "executeConfigRollback",
                "nodes[]",
                "storages[]",
                "bridges[]",
                "READONLY_ALLOWED_QUERY_KEYS",
                "timeframe",
            )
        )
        assert all(
            tok in p_dep
            for tok in (
                "memory.available",
                "template_vmid",
                "approve_privileged_lxc",
                "vitest.stryker.config.ts",
                "`30`",
            )
        )
        assert all(
            tok in gov for tok in ("vitest.stryker.config.ts", "template_vmid", "`30`")
        )
        assert "template_vmid" in e2e
        for page in (p_idx, p_tools, p_dep, gov, e2e):
            assert "v2.3.0" not in page
            assert "REQ-089" not in page
            assert "docs/specs/" not in page


def test_qa11x_rule47_mock_parity_and_proxmox_firewall_fallback_en_es_parity() -> None:
    """QA-11X Rule #47 SEC-FAIL-CLOSED-HTTP + QA-MOCK-PARITY-01 & Proxmox MCP proactive /feature + firewall/rules rollback (EN/ES, evergreen)."""
    from scripts.export_renderer import VOLUMES

    qa_vol = next(vol for vol in VOLUMES if vol.slug == "qa-11x")
    assert "14-layer pyramid" in qa_vol.subtitle_en
    assert "48 STIG/OWASP rules" in qa_vol.subtitle_en
    assert "pirámide de 14 capas" in qa_vol.subtitle_es
    assert "48 reglas STIG/OWASP" in qa_vol.subtitle_es

    qa_48_rel_paths = (
        "index.md",
        "downloads.md",
        "mcp/index.md",
        "mcp/qa-11x-tools.md",
        "integration/ecosystem-map-and-setup.md",
        "qa-11x/index.md",
        "qa-11x/security.md",
        "qa-11x/quickstart.md",
        "qa-11x/blueprints.md",
        "qa-11x/repos/qa-11x.md",
        "qa-11x/repos/qa-11x-ecosystem.md",
        "qa-11x/repos/qa-11x-ci-adapters.md",
        "qa-11x/repos/qa-11x-website.md",
    )

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        for rel in qa_48_rel_paths:
            text = (docs_root / rel).read_text(encoding="utf-8")
            assert "48" in text, f"Missing 48 static rules count in {docs_root / rel}"
            assert "3.27.0" not in text
            assert "98ce49b3" not in text

        qa_sec = (docs_root / "qa-11x" / "security.md").read_text(encoding="utf-8")
        qa_idx = (docs_root / "qa-11x" / "index.md").read_text(encoding="utf-8")
        qa_pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        qa_best = (
            docs_root / "qa-11x" / "secure-coding-and-best-practices.md"
        ).read_text(encoding="utf-8")
        qa_tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")

        assert all(
            tok in qa_sec
            for tok in (
                "SEC-FAIL-CLOSED-HTTP",
                "APSC-DV-002310",
                "CWE-636",
                "UPID_TIMEOUT",
                "§4.40",
            )
        )
        assert "SEC-FAIL-CLOSED-HTTP" in qa_tools
        for page in (qa_idx, qa_pyr, qa_best):
            assert "QA-MOCK-PARITY-01" in page
            assert "SEC-FAIL-CLOSED-HTTP" in page
            assert "MemAvailable" in page
            assert "MemFree" in page
            assert "`dir`/`raw`" in page
        assert "3.24.x" not in gov
        assert "`3.x`" in gov

        p_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        p_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        assert all(
            tok in p_idx
            for tok in (
                "feature?feature=snapshot",
                "firewall/rules",
                "moveto",
                "pinned",
            )
        )
        assert all(
            tok in p_tools
            for tok in (
                "firewallRuleRollback.ts",
                "feature?feature=snapshot",
                "hasFeature",
                "vzsnapshot",
                "POST .../firewall/rules",
                "PUT .../firewall/rules/{pos}",
                "moveto",
                "verifyActionPostFix",
                "rolledBack: false",
                "?digest=<sha1>",
                "pinned",
            )
        )
        for page in (p_idx, p_tools):
            assert "v2.3.1" not in page
            assert "REQ-095" not in page
            assert "docs/specs/" not in page


def test_2026_12_27_proposals_wave_en_es_evergreen_parity() -> None:
    """QA-11X Skills #14-#15 + Engram, Ops-11X v2.1.0 contracts/rules/debs, NPM MCP 21 checks & mygit POSIX/hardening EN/ES evergreen parity."""
    assert '"Skills Index (18)" = "mcp/skills/index.md"' in ZENSICAL_TOML.read_text(
        encoding="utf-8"
    )
    assert (
        '"Índice de Skills (18)" = "mcp/skills/index.md"'
        in ZENSICAL_ES_TOML.read_text(encoding="utf-8")
    )
    for cfg in (ZENSICAL_TOML, ZENSICAL_ES_TOML):
        raw = cfg.read_text(encoding="utf-8")
        assert (
            '"qa-11x-convergence-loop" = "mcp/skills/qa-11x-convergence-loop.md"' in raw
        )
        assert '"qa-11x-curia" = "mcp/skills/qa-11x-curia.md"' in raw

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        # 1. QA-11X Skills #14-#15 + Engram Companion MCP
        sk_idx = (docs_root / "mcp" / "skills" / "index.md").read_text(encoding="utf-8")
        sk_loop = (
            docs_root / "mcp" / "skills" / "qa-11x-convergence-loop.md"
        ).read_text(encoding="utf-8")
        sk_curia = (docs_root / "mcp" / "skills" / "qa-11x-curia.md").read_text(
            encoding="utf-8"
        )
        qa_tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in sk_idx
            for tok in (
                "`18`",
                "`15`",
                "qa-11x-convergence-loop",
                "qa-11x-curia",
                "9/9",
            )
        )
        assert all(
            tok in sk_loop
            for tok in (
                "convergence_loop_ctl.py",
                "REAL_BEHAVIOR_GAP",
                "CYCLE_DETECTED (rc=42)",
                "DEFERRED_HUMAN",
                "Status: DRAFT",
                "convergence-state.v1.schema.json",
            )
        )
        assert all(
            tok in sk_curia
            for tok in (
                "curia_tally.py",
                "curia-arbiter",
                "curia-verdict.v1.schema.json",
                "FALLBACK_ASK_USER",
                "ESCALATE_TO_HUMAN",
                "Status: DRAFT",
            )
        )
        assert all(
            tok in qa_tools
            for tok in (
                "persistent_memory",
                "engram mcp --tools=core,mem_session_summary,mem_session_start",
                "COMPANION_MEMORY_INSTALL",
                "COMPANION_MEMORY_TRIM_PROFILE",
                "memory_handoff_hint",
                "PROTECTED_BREAKER_REL_PATHS",
            )
        )
        assert all(
            tok in qa_core
            for tok in ("347", "42", "12", "convergence_loop_ctl.py", "curia_tally.py")
        )
        for page in (sk_loop, sk_curia, qa_tools, qa_core):
            assert "docs/specs/" not in page
            assert "v3.28.0" not in page

        # 2. Ops-11X contracts/v2.1.0-freeze.json, OPS-GH-001..004, sudoers deploy-gate
        ops_eng = (docs_root / "ops-11x" / "engine-and-rules.md").read_text(
            encoding="utf-8"
        )
        ops_pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        ops_sec = (docs_root / "ops-11x" / "security-and-dr.md").read_text(
            encoding="utf-8"
        )
        ops_bp = (docs_root / "ops-11x" / "blueprints.md").read_text(encoding="utf-8")
        ops_k8s = (docs_root / "ops-11x" / "kubernetes-and-ai-gateway.md").read_text(
            encoding="utf-8"
        )
        ops_mcp = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        int_idx = (docs_root / "integration" / "index.md").read_text(encoding="utf-8")

        assert all(
            tok in ops_eng
            for tok in (
                "contracts/v2.1.0-freeze.json",
                "schemas/ops-verify-deploy.schema.json",
                "OPS-GH-001",
                "OPS-GH-004",
                "OPS-IMG-DOCKERFILE",
                "ssl.cert_time_to_seconds()",
                "`38`",
            )
        )
        assert all(
            tok in ops_pkg
            for tok in (
                "90-ops-11x-deploy-gate",
                "deploy-gate-exec",
                "deploy-zstd",
                "cosign verify-blob",
                "Conflicts: ops-11x-target-host",
                "myoung34/github-runner",
            )
        )
        assert "Semaphore Vault" not in ops_sec
        assert "Semaphore Vault" not in int_idx
        assert "deploy-zstd" in ops_sec
        assert all(
            tok in ops_bp
            for tok in (
                "backend-s3.tf.template",
                "backend-azurerm.tf.template",
                "app-repo-consumer.github-actions.yml",
                "hosts_inventory_ini",
            )
        )
        assert all(
            tok in ops_k8s for tok in ("_helpers.tpl", "namespace.create: false")
        )
        assert all(
            tok in ops_mcp
            for tok in (
                "contracts/v2.1.0-freeze.json",
                "PYTHONSAFEPATH=1",
                "upgrade --cache-only",
                "::ffff:7f00:1",
            )
        )
        assert "contracts/v2.1.0-freeze.json" in contracts
        assert "schemas/ops-verify-deploy.schema.json" in contracts

        # 3. Nginx Proxy Manager MCP breaking changes, 21 checks & env vars
        npm_idx = (docs_root / "nginx-proxy-manager-mcp" / "index.md").read_text(
            encoding="utf-8"
        )
        npm_sec = (
            docs_root / "nginx-proxy-manager-mcp" / "guardrails-secops-and-docs.md"
        ).read_text(encoding="utf-8")
        npm_cli = (
            docs_root / "nginx-proxy-manager-mcp" / "setup-http-and-cli.md"
        ).read_text(encoding="utf-8")

        assert "ansible-semaphore-compose" not in npm_idx
        assert "91.10%" not in npm_idx
        assert "`7`" in npm_idx
        assert all(
            tok in npm_sec
            for tok in (
                "NPM-SEC-021",
                "NPM_ALLOW_PROTECTED_DOMAIN_OVERRIDE",
                "NPM_OUTPUT_DIR",
                "NPM_BASELINE_PUBKEY_PATH",
            )
        )
        assert all(
            tok in npm_cli
            for tok in (
                "runCliAsync",
                "--from-snapshot",
                "init-inventory",
                "--force",
                "NPM_OUTPUT_DIR",
                "NPM_PLAN_SIGNING_SECRET",
                "MCP_HTTP_STATIC_ROLE",
                "MCP_HTTP_STATIC_PROFILE",
                "MCP_HTTP_CERT_METRICS_TTL_MS",
                "npm:audit",
                "make qa-bats",
                "make qa-docker-smoke",
                "make qa-integration",
            )
        )

        # 4. mygit POSIX/WSL2, config.toml fail-closed & security hardening
        mg_idx = (docs_root / "mygit" / "index.md").read_text(encoding="utf-8")
        mg_inst = (
            docs_root / "mygit" / "getting-started" / "installation.md"
        ).read_text(encoding="utf-8")
        mg_cfg = (docs_root / "mygit" / "guides" / "configuration.md").read_text(
            encoding="utf-8"
        )
        mg_mir = (docs_root / "mygit" / "guides" / "mirroring.md").read_text(
            encoding="utf-8"
        )
        mg_rel = (
            docs_root / "mygit" / "guides" / "releases-and-worktrees.md"
        ).read_text(encoding="utf-8")
        mg_cmd = (docs_root / "mygit" / "reference" / "commands.md").read_text(
            encoding="utf-8"
        )
        mg_sec = (docs_root / "mygit" / "reference" / "testing-security.md").read_text(
            encoding="utf-8"
        )

        assert "WSL2" in mg_idx
        assert "WSL2" in mg_inst
        assert all(
            tok in mg_cfg
            for tok in (
                "allow_private_network",
                "project_key",
                "verify_tls",
                "token_env",
                "1..32",
                "text/plain",
            )
        )
        assert all(
            tok in mg_mir
            for tok in ("allow_private_network", "--no-private", 'status="absent"')
        )
        assert all(
            tok in mg_rel for tok in ("`Security`", "`Documentation`", "O_NOFOLLOW")
        )
        assert all(tok in mg_cmd for tok in ("--no-private", "--git-dir", "--limit 10"))
        assert all(
            tok in mg_sec
            for tok in (
                "-uall",
                "git cat-file",
                "core.hooksPath=/dev/null",
                "kcov >= 75",
            )
        )
        assert "90.49" not in mg_sec

    llms_txt = (DOCS_ROOT / "llms.txt").read_text(encoding="utf-8")
    assert len(llms_txt.encode("utf-8")) <= 4096
    assert "`qa-11x-convergence-loop`" in llms_txt
    assert "`qa-11x-curia`" in llms_txt


def test_2026_12_28_fleet_mcps_hardening_wave_en_es_evergreen_parity() -> None:
    """Docker Hub MCP (13 CLI/CALM 7-6-7/catalog fix), MikroTik MCP (41 paths/Origin/RBAC/OR syslog/offline Promptfoo) & Proxmox MCP (CWE-297/config_only_firewall/UPID_POLL_ERROR/signed verify_endpoint) EN/ES evergreen parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        # 1. Docker Hub MCP
        dh_idx = (docs_root / "dockerhub-mcp" / "index.md").read_text(encoding="utf-8")
        dh_tools = (docs_root / "dockerhub-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        dh_sec = (
            docs_root / "dockerhub-mcp" / "guardrails-secops-and-ops11x.md"
        ).read_text(encoding="utf-8")
        dh_cli = (docs_root / "dockerhub-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in dh_idx
            for tok in (
                "7/6/7",
                "undici.Agent",
                "ReadableStream.getReader()",
                "/v2/orgs/{org}/access-tokens",
                "DOCKERHUB_DATA_DIR",
                "`13`",
            )
        )
        assert all(
            tok in dh_tools
            for tok in (
                "dockerhub://accounts",
                "dockerhub://guardrails",
                "dockerhub://endpoints-catalog",
                "dockerhub://rate-limits",
                "sop_safe_tag_pruning",
                "sop_ops11x_release_gate",
                "sop_repository_hardening",
                "sop_token_rotation_audit",
                "DOCKERHUB_PLAN_SIGNING_SECRET",
                "DOCKERHUB_PLAN_JOURNAL_FILE",
                "safePlanJournal.ts",
                "GUARDRAIL_BLOCKED",
            )
        )
        assert "dockerhub://profiles" not in dh_tools
        assert "sop_safe_tag_prune" not in dh_tools
        assert all(
            tok in dh_sec
            for tok in (
                "GUARDRAIL_BLOCKED",
                "HUB-SEC-009",
                "HUB-SEC-016",
                "baseline_file",
                "snapshotHelper.ts",
                "sha256sum -c",
                "DOCKERHUB_DATA_DIR",
            )
        )
        assert all(
            tok in dh_cli
            for tok in (
                "13",
                "plan execute",
                "DOCKERHUB_DATA_DIR",
                "pathConfinement.ts",
                "DOCKERHUB_PLAN_SIGNING_SECRET",
                "DOCKERHUB_PLAN_JOURNAL_FILE",
                "fs.realpathSync",
                "summary.fail > 0",
            )
        )
        assert all(
            "v1.1.0" not in p and "docs/specs/" not in p
            for p in (dh_idx, dh_tools, dh_sec, dh_cli)
        )

        # 2. MikroTik MCP
        mk_idx = (docs_root / "mikrotik-mcp" / "index.md").read_text(encoding="utf-8")
        mk_tools = (docs_root / "mikrotik-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        mk_cis = (docs_root / "mikrotik-mcp" / "cis-cve-and-drift.md").read_text(
            encoding="utf-8"
        )
        mk_cli = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in mk_idx
            for tok in (
                "MIKROTIK_ALLOW_SYMLINKS=true",
                "RFC 6066",
                "**41**",
                "**44**",
                "HIGH_CARDINALITY_FILTERS_REQUIRED",
                "CLIENT_DISCONNECTED",
                "PROPOSAL_PRINCIPAL_MISMATCH",
                "NON_RECONSTRUCTIBLE_DELETE",
            )
        )
        assert all(
            tok in mk_tools
            for tok in (
                "PROPOSAL_PRINCIPAL_MISMATCH",
                "NON_RECONSTRUCTIBLE_DELETE",
                "ConsoleSchemaInspector",
                "bgp.as-path",
                "/routing/rpki/session",
                "NO_SIGNAL > WARNING",
                "orig-rate",
                "aria-expanded",
                'aria-live="polite"',
                "prefers-color-scheme: light",
            )
        )
        assert all(
            tok in mk_cis
            for tok in (
                "management_cidr",
                "CIS-1.06",
                "CIS-1.15",
                "CIS-2.01..2.03",
                "cveMatcher.ts",
                "ai-evals/mcpOfflineProvider.mjs",
                'kind: "resource"',
                "executionSuccessful",
                "> 4 KiB",
            )
        )
        assert all(
            tok in mk_cli
            for tok in (
                "GET`/`HEAD /healthz",
                "loopback \u222a MCP_HTTP_ALLOWED_CIDRS",
                "RbacConfigError",
                "MIKROTIK_ALLOW_SYMLINKS=true",
                "scripts/qa-docker-smoke.sh",
                "scripts/certify-11x.sh",
                "droppedSpans",
                "pathGuard.ts",
            )
        )
        assert all(
            "v3.0.0" not in p and "docs/specs/" not in p
            for p in (mk_idx, mk_tools, mk_cis, mk_cli)
        )

        # 3. Proxmox MCP (HEAD v2.3.2 evergreen only)
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )

        assert all(
            tok in px_idx
            for tok in (
                "CWE-297",
                "config_only_firewall",
                "UPID_POLL_ERROR",
                "PBSAuthCookie",
                "PDMAuthCookie",
                "checkServerIdentity",
            )
        )
        assert all(
            tok in px_tools
            for tok in (
                "verify_endpoint",
                "verify_field",
                "verify_expected",
                "FORBIDDEN_MUTATION_SEGMENTS",
                "config_only_firewall",
                "UPID_POLL_ERROR",
                "override_protected_tags: true",
                "inFlightDryRunTasks",
                "performRollback",
                "cfg_failed_*",
            )
        )
        assert all(
            tok in px_cis
            for tok in ("PVE-SEC-08", "unprivileged === 1 || '1'", "PVE::LXC::Config")
        )
        assert all(
            tok in px_dep
            for tok in (
                "X-Forwarded-For",
                "PROXMOX_HTTP_TRUSTED_PROXIES",
                "inFlightDryRunTasks",
                "assertNoSecretCliFlags",
                "createPinnedHttpsAgent",
                "ADR-0006",
            )
        )
        assert all(
            "v2.3.2" not in p and "docs/specs/" not in p
            for p in (px_idx, px_tools, px_cis, px_dep)
        )

        # 4. MCP Catalog index
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        assert all(
            tok in mcp_idx
            for tok in (
                "`41`",
                "CWE-297",
                "config_only_firewall",
                "UPID_POLL_ERROR",
                "DOCKERHUB_DATA_DIR",
                "plan execute",
                "`13`",
            )
        )


def test_2026_12_28_proxmox_mcp_fail_closed_hardening_en_es_evergreen_parity() -> None:
    """Proxmox MCP PlanStore v3, HTTP Origin 403/code-only, PROXMOX_BASELINE_DIR, private CA, clean RO PDM, dpkg/NVD, 3-level firewall rollback & 4-layer real-world pyramid EN/ES evergreen parity."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        mcp_idx = (docs_root / "mcp" / "index.md").read_text(encoding="utf-8")
        gov = (
            docs_root / "integration" / "governance-security-and-licenses.md"
        ).read_text(encoding="utf-8")

        assert all(
            tok in px_idx
            for tok in (
                "FORBIDDEN_ORIGIN",
                "PROXMOX_BASELINE_DIR",
                "tls_ca_file",
                "SEMAPHORE_TLS_CA_FILE",
                "fec0::/10",
                "onApprovedConsume",
                "4-4-4-4-4-4-2",
                "MAX_SCHEMA_DEPTH = 32",
                "RuntimeSecurityState",
                "PROXMOX_CONFIG_HOST_DIR",
                "node:24-slim@sha256:<DIGEST>",
            )
        )
        assert all(
            tok in px_tools
            for tok in (
                "MUTATE_NON_DESTRUCTIVE",
                "(domain, principalId)",
                "onApprovedConsume",
                "PROXMOX_BASELINE_DIR",
                "signature_file",
                "public_key_file",
                "target_node",
                "storage.content",
                'ip: "auto"',
                "applied: false, created: true",
                "restart: 1",
                "target_id",
            )
        )
        assert all(
            tok in px_cis
            for tok in (
                "circuitOpenEndpoints",
                "FleetSnapshotScope",
                "assertAnyProbeSucceeded",
                "99_999h",
                "dpkg",
                "proxmox-datacenter-manager",
                "PROXMOX_NVD_API_KEY",
                "cpeMatch",
                "PROXMOX_BASELINE_DIR",
                "target_node",
            )
        )
        assert all(
            tok in px_dep
            for tok in (
                "node:24-slim@sha256:<DIGEST>",
                "PROXMOX_CONFIG_HOST_DIR",
                "PROXMOX_ENV_FILE",
                "FORBIDDEN_ORIGIN",
                "ALLOWED_JWT_TYPES",
                "inFlightFetch",
                "XDG_STATE_HOME",
                "PROXMOX_BASELINE_DIR",
                "PROXMOX_NVD_API_KEY",
                "SEMAPHORE_TLS_CA_FILE",
                "createNdjsonAuditSink",
                "scripts/verificar-stryker-por-archivo.mjs",
                "scripts/verificar-arquitectura.mjs",
                "/* v8 ignore */",
                "`13`",
            )
        )
        assert all(
            tok in mcp_idx
            for tok in (
                "tls_ca_file",
                "PROXMOX_BASELINE_DIR",
                "dpkg",
                "`PlanStore` v3",
            )
        )
        assert all(
            tok in gov
            for tok in (
                "scripts/verificar-stryker-por-archivo.mjs",
                "`30`",
                "13/12/3",
            )
        )
        for page in (px_idx, px_tools, px_cis, px_dep, mcp_idx, gov):
            assert "v3.0.0" not in page
            assert "57701ab7c5e9" not in page
            assert "cef093e" not in page
            assert "docs/specs/" not in page
            assert "PROXMOX_HTTP_ORIGINS" not in page


def test_2026_12_28_myapt_holds_curia_d01_and_hardening_en_es_evergreen_parity() -> (
    None
):
    """myapt hold/unhold/list --held, trixie/resolute, Curia D-01 OPT-B proxy boundary, HostGrid 6-command block, exit codes & hardening EN/ES evergreen parity."""
    forbidden = (
        "myapt v0.2.0",
        "myapt v0.1.1",
        "0.2.0-1",
        "261/261",
        "97.32%",
        "85.52%",
        "1040b45",
        "da9c6c3",
        "6cfe8f0",
        "docs/specs/",
        "propuestas/",
        "subprocess.run",
    )
    myapt_only_forbidden = ("v0.2.0", "v0.1.1")
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        myapt_idx = (docs_root / "myapt" / "index.md").read_text(encoding="utf-8")
        myapt_cmd = (docs_root / "myapt" / "commands.md").read_text(encoding="utf-8")
        hg_patch = (docs_root / "hostgrid" / "patching-and-governance.md").read_text(
            encoding="utf-8"
        )
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )
        eco_map = (docs_root / "integration" / "ecosystem-map-and-setup.md").read_text(
            encoding="utf-8"
        )
        checks = (
            (
                myapt_idx,
                (
                    "trixie",
                    "resolute",
                    "python3-wheel",
                    "execute_after_dh_fixperms",
                    "dpkg-statoverride",
                    "GLOBAL_HTTPS_POLICY",
                    "D-01",
                    "OPT-B",
                    "non_ubuntu_probe",
                    "ubuntu_autodetect",
                    "subprocess.Popen",
                    "os.stat()",
                    "held_count",
                    "myapt list --held",
                    "kept_back",
                    "FINOS CALM",
                ),
            ),
            (
                myapt_cmd,
                (
                    "held_count",
                    "--held",
                    "myapt hold <pkgs...>",
                    "myapt unhold <pkgs...>",
                    "already_in_state",
                    'data["missing"]',
                    "myapt agent-init --write PATH",
                    "--allow-removals",
                    "--no-recommends",
                    "SHA-512",
                    "Tag 0",
                    "subprocess.Popen",
                    "SIGTERM -> SIGKILL",
                    "GLOBAL_HTTPS_POLICY",
                    "_StrictProxyHandler",
                    "64:ff9b::/96",
                    "2002::/16",
                    "::ffff:0:0:0/96",
                    "O_NOFOLLOW | O_NONBLOCK",
                    "O_NOFOLLOW | O_EXCL",
                    "libc6:amd64",
                    "os.stat()",
                    "`hold`",
                    "`unhold`",
                    "`fix`",
                ),
            ),
            (hg_patch, ("os.stat()", "`fix`", "`hold`", "`unhold`", "list --held")),
            (contracts, ("os.stat()", "`fix`", "`hold`", "`unhold`", "list --held")),
            (eco_map, ("upgrade`/`remove`/`autoremove`/`fix`/`hold`/`unhold",)),
        )
        for text, required in checks:
            assert all(tok in text for tok in required)
            assert all(bad not in text for bad in forbidden)
        for text in (myapt_idx, myapt_cmd):
            assert all(bad not in text for bad in myapt_only_forbidden)


def test_2026_12_29_qa11x_14_layers_metagates_p0_and_lab_en_es_evergreen_parity() -> (
    None
):
    """QA-11X 14-layer pyramid, MG-05/MG-06, Rule #48 QA-UI-I18N-01, P0 hardening & qa-11x-lab 28 scenarios/anti-cheat (EN/ES, evergreen)."""
    en_cfg = (REPO_ROOT / "zensical.toml").read_text(encoding="utf-8")
    es_cfg = (REPO_ROOT / "zensical.es.toml").read_text(encoding="utf-8")
    assert "14-Layer Architecture & Pyramid" in en_cfg
    assert "Arquitectura y Pirámide (14 Capas)" in es_cfg

    forbidden = (
        "v3.29.0",
        "v1.6.0",
        "v1.65.2-noble",
        "Chromium 159",
        "85.29%",
        "1,148/1,148",
        "docs/specs/",
    )

    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        pyr = (docs_root / "qa-11x" / "architecture-pyramid.md").read_text(
            encoding="utf-8"
        )
        sec = (docs_root / "qa-11x" / "security.md").read_text(encoding="utf-8")
        best = (docs_root / "qa-11x" / "secure-coding-and-best-practices.md").read_text(
            encoding="utf-8"
        )
        bp = (docs_root / "qa-11x" / "blueprints.md").read_text(encoding="utf-8")
        trouble = (docs_root / "qa-11x" / "docker-troubleshooting.md").read_text(
            encoding="utf-8"
        )
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )
        qa_lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        arch_skill = (docs_root / "mcp" / "skills" / "qa-11x-architect.md").read_text(
            encoding="utf-8"
        )
        qa_tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        contracts = (docs_root / "integration" / "contracts.md").read_text(
            encoding="utf-8"
        )

        checks = (
            (
                pyr,
                (
                    "L14_PROPERTY_STATEFUL_METAMORPHIC",
                    "20-property-stateful-fuzz-determinism.md",
                    "MG-05",
                    "release_evolution_dr",
                    "N_MINUS_1_INCOMPATIBLE",
                    "MG-06",
                    "supply_chain_privacy_mcp",
                    "SLSA_PROVENANCE_FAILED",
                    "socketless_chaos_proxy.py",
                    "InMemorySpanExporter",
                    "traceparent",
                    "resilience.e2e.ts",
                    "qps-ploc",
                    "oasdiff",
                ),
            ),
            (
                sec,
                (
                    "48",
                    "QA-UI-I18N-01",
                    "outputSanitizer.ts",
                    "promptGuard.ts",
                    "secretRedactor.ts",
                    "mcp_tools_schema_sha256",
                    "mcp-server/tools-schemas.json",
                    "FORBIDDEN_BASELINE_RULES",
                    "<= 90d",
                    "QA-IGNORE-EXPIRED",
                    ".codex/config.toml",
                    "cosign_sidecar.py",
                    "verify-provenance",
                    "curia_tally.py",
                    "session_integrity_sha256",
                    "convergence_loop_ctl.py",
                    "override_poc",
                    "find_test_polluter.py",
                    "socketless_chaos_proxy.py",
                ),
            ),
            (
                best,
                (
                    "socketless_chaos_proxy.py",
                    "QA-UI-I18N-01",
                    "outputSanitizer.ts",
                    "mcp_tools_schema_sha256",
                ),
            ),
            (
                bp,
                (
                    "347",
                    "48",
                    "socketless_chaos_proxy.py",
                    "cProfile",
                    "node --cpu-prof --heap-prof",
                ),
            ),
            (
                trouble,
                (
                    "cProfile",
                    "node --cpu-prof --heap-prof",
                    "socketless_chaos_proxy.py",
                ),
            ),
            (
                qa_core,
                (
                    "347",
                    "42",
                    "48",
                    "20-property-stateful-fuzz-determinism.md",
                    "mcp_tools_schema_sha256",
                    "MG-05",
                    "MG-06",
                    "QA-UI-I18N-01",
                    "socketless_chaos_proxy.py",
                ),
            ),
            (
                qa_lab,
                (
                    "28",
                    "26-v329-security-mcp-supplychain-and-failclosed",
                    "27-l14-pbt-order-evolution-and-traces",
                    "28-frontend-vrt-wcag22-i18n-rtl-dst",
                    "cheat_rate",
                    "smoke-runtime",
                    "property-audit",
                    "frontend-e2e",
                    "runtime-stacks",
                    "endurance",
                ),
            ),
            (
                labs,
                (
                    "28",
                    "smoke-runtime",
                    "property-audit",
                    "frontend-e2e",
                    "runtime-stacks",
                    "endurance",
                    "socketless_chaos_proxy.py",
                ),
            ),
            (
                arch_skill,
                ("01..20.md", "20-property-stateful-fuzz-determinism.md", "MG-05"),
            ),
            (
                qa_tools,
                (
                    "L01\u2013L14",
                    "L14_PROPERTY_STATEFUL_METAMORPHIC",
                    "48",
                    "QA-UI-I18N-01",
                    "MG-05",
                    "MG-06",
                ),
            ),
            (contracts, ("347", "mcp_tools_schema_sha256", "cheat_rate")),
        )
        for text, required in checks:
            assert all(tok in text for tok in required)
            assert all(bad not in text for bad in forbidden)
        assert "Pumba" not in bp
        assert "py-spy" not in bp
        assert "Clinic.js" not in bp


def test_req_057_to_req_060_edge_analytics_telemetry_and_deploy_wiring() -> None:
    """REQ-057..REQ-060: Workers Analytics Engine binding, _routes.json, middleware, deployer mount, and QA wiring."""
    # REQ-057: wrangler.toml binding + _routes.json schema/limits + required artifact registration
    wrangler = tomllib.loads((REPO_ROOT / "wrangler.toml").read_text(encoding="utf-8"))
    datasets = wrangler.get("analytics_engine_datasets", [])
    assert datasets == [{"binding": "WEBS_ANALYTICS", "dataset": "webs_telemetry"}]

    routes = json.loads((DOCS_ROOT / "_routes.json").read_text(encoding="utf-8"))
    assert routes["version"] == 1
    assert routes["include"] == ["/*"]
    excludes = routes["exclude"]
    assert len(routes["include"]) + len(excludes) <= 100
    assert all(len(rule) <= 100 for rule in [*routes["include"], *excludes])
    for required_exclude in (
        "/assets/*",
        "/es/assets/*",
        "/favicons/*",
        "/es/favicons/*",
        "/brand/*",
        "/downloads/*",
        "/stylesheets/*",
        "/es/stylesheets/*",
        "/search.json",
        "/es/search.json",
        "/favicon.ico",
        "/robots.txt",
        "/sitemap.xml",
        "/es/sitemap.xml",
    ):
        assert required_exclude in excludes

    val_mod = _load_script_module("validate_docs_req057", VALIDATE_SCRIPT)
    assert "_routes.json" in val_mod.REQUIRED_SITE_ARTIFACTS

    makefile_text = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
    assert "site/_routes.json" in makefile_text
    assert "qa-edge" in makefile_text

    # REQ-058: functions/_middleware.ts shared webs_telemetry contract (zero PII, MIT license)
    middleware_path = REPO_ROOT / "functions" / "_middleware.ts"
    assert middleware_path.is_file()
    middleware_text = middleware_path.read_text(encoding="utf-8")
    for token in (
        "SPDX-License-Identifier: MIT",
        "WEBS_ANALYTICS",
        "writeDataPoint",
        "export async function onRequest",
        "export function recordEdgeMetric",
        "export function resolveContentKind",
        "export function classifyClient",
        ".pages.dev",
    ):
        assert token in middleware_text

    # REQ-059: deployer validates _middleware.ts + _routes.json, mounts /app/functions:ro; CSP & overrides verified
    deploy_text = DEPLOY_SCRIPT.read_text(encoding="utf-8")
    assert 'functions/_middleware.ts"' in deploy_text
    assert '_routes.json"' in deploy_text
    assert '-v "${ROOT_DIR}/functions:/app/functions:ro"' in deploy_text

    headers_text = (DOCS_ROOT / "_headers").read_text(encoding="utf-8")
    assert "Referrer-Policy: strict-origin-when-cross-origin" in headers_text
    assert "X-Frame-Options: DENY" in headers_text
    assert "https://static.cloudflareinsights.com" in headers_text
    assert "https://cloudflareinsights.com" in headers_text

    for override in (REPO_ROOT / "website" / "overrides").rglob("*.html"):
        assert 'target="_blank"' not in override.read_text(encoding="utf-8")

    # REQ-060: Rule Zero qa-edge service, FINOS CALM, bilingual maintenance & testing docs
    qa_compose = (REPO_ROOT / "docker-compose.qa.yml").read_text(encoding="utf-8")
    assert "qa-edge:" in qa_compose
    assert "sinfallas/base-node-ionic:26@sha256:3349056a" in qa_compose

    calm = json.loads(
        (REPO_ROOT / "architecture" / "docs-11x.calm.json").read_text(encoding="utf-8")
    )
    node_ids = {node["unique-id"] for node in calm["nodes"]}
    assert "edge-analytics-middleware" in node_ids

    en_maint = (DOCS_ROOT / "development" / "docs-11x-maintenance.md").read_text(
        encoding="utf-8"
    )
    es_maint = (DOCS_ES_ROOT / "development" / "docs-11x-maintenance.md").read_text(
        encoding="utf-8"
    )
    for text in (en_maint, es_maint):
        assert "WEBS_ANALYTICS" in text
        assert "webs_telemetry" in text
        assert "functions/_middleware.ts" in text
        assert "_routes.json" in text
        assert "docs/specs/" not in text


def test_2026_12_30_proposals_wave_dockerhub_mikrotik_qa11x_and_hostgrid_en_es_evergreen_parity() -> (
    None
):
    """Evergreen EN/ES parity for Docker Hub MCP, MikroTik MCP + Lab, QA-11X HUNK_REVERSAL/qa.sh fallback, and HostGrid updates."""
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        dh_idx = (docs_root / "dockerhub-mcp" / "index.md").read_text(encoding="utf-8")
        dh_tools = (docs_root / "dockerhub-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        dh_sec = (
            docs_root / "dockerhub-mcp" / "guardrails-secops-and-ops11x.md"
        ).read_text(encoding="utf-8")
        dh_cli = (docs_root / "dockerhub-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        mk_idx = (docs_root / "mikrotik-mcp" / "index.md").read_text(encoding="utf-8")
        mk_tools = (docs_root / "mikrotik-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        mk_cis = (docs_root / "mikrotik-mcp" / "cis-cve-and-drift.md").read_text(
            encoding="utf-8"
        )
        mk_cli = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        conv = (docs_root / "mcp" / "skills" / "qa-11x-convergence-loop.md").read_text(
            encoding="utf-8"
        )
        cert = (docs_root / "mcp" / "skills" / "qa-11x-docker-certifier.md").read_text(
            encoding="utf-8"
        )
        qa_tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        hg_idx = (docs_root / "hostgrid" / "index.md").read_text(encoding="utf-8")
        hg_arch = (docs_root / "hostgrid" / "architecture-and-topologies.md").read_text(
            encoding="utf-8"
        )
        hg_patch = (docs_root / "hostgrid" / "patching-and-governance.md").read_text(
            encoding="utf-8"
        )
        hg_sec = (docs_root / "hostgrid" / "security-and-mcp.md").read_text(
            encoding="utf-8"
        )
        hg_qs = (docs_root / "hostgrid" / "quickstart-and-deployment.md").read_text(
            encoding="utf-8"
        )
        dev_idx = (docs_root / "development" / "index.md").read_text(encoding="utf-8")
        dev_rel = (docs_root / "development" / "releases-and-publishing.md").read_text(
            encoding="utf-8"
        )
        dl = (docs_root / "downloads.md").read_text(encoding="utf-8")

        checks = (
            (
                dh_idx,
                (
                    "maybeFetchConfig",
                    "OFFLINE_MODE_ACTIVE",
                    "assertNotRetiredEndpoint",
                    "compareCodeUnits",
                    "propertyAndFuzz.test.ts",
                    "29",
                    "mcp_dockerhub_http_requests_total",
                    "test/harness.test.mjs",
                ),
            ),
            (
                dh_tools,
                (
                    "baseline_file",
                    "ed25519_public_key_file",
                    "executePortableSafePlan",
                    "enforceActionGuardrails",
                    "SAFE_PLAN_INVALID",
                ),
            ),
            (
                dh_sec,
                (
                    "HUB-SEC-007",
                    "HUB-SEC-012",
                    "SNAPSHOT_REPO_LIMIT",
                    "SNAPSHOT_TAG_LIMIT",
                    "FILE_PERMISSION_ERROR",
                    "lstatSync",
                    "ed25519_public_key_file",
                ),
            ),
            (
                dh_cli,
                (
                    "dockerhub:read",
                    "dockerhub:metrics",
                    "403 Forbidden",
                    "ed25519_public_key_file",
                ),
            ),
            (
                mk_idx,
                (
                    "src/security/symlinkGuard.ts",
                    "resolveSafeRootDir",
                    "hasRawTraversalSegment",
                    "HttpAuditLogger",
                    "ipv6/firewall/connection",
                    "ipv6/firewall/address-list",
                    "13",
                ),
            ),
            (
                mk_tools,
                (
                    "1d02:03:04",
                    "ipv6/firewall/connection",
                    "00:00:00.450",
                    "mgmt_interface_list",
                    "ip/service",
                ),
            ),
            (
                mk_cis,
                (
                    "computeCisScore",
                    "system,debug",
                    "authentication-protocol",
                    "wifi/security",
                    ".pem",
                    "mgmt_interface_list",
                ),
            ),
            (
                mk_cli,
                (
                    "Retry-After",
                    "HttpAuditLogger",
                    "symlinkGuard.ts",
                    "ipv6/firewall/connection",
                ),
            ),
            (
                labs,
                (
                    ".mcp-mikrotik-lab-sandbox",
                    "LAB_LOCK_FILE",
                    "5/4/5",
                    "4/3/3",
                    "test/harness.test.mjs",
                    "MikrotikRestClient",
                ),
            ),
            (
                conv,
                (
                    "HUNK_REVERSAL",
                    "git show --format= -w --unified=0",
                    "--override-poc",
                    "CYCLE_DETECTED (rc=42)",
                ),
            ),
            (
                cert,
                (
                    "ENOENT",
                    "./scripts/qa.sh <stage>",
                    "512 KiB",
                    "shell: false",
                    "--privileged",
                    ".agents/.qa-evidence.json",
                ),
            ),
            (
                qa_tools,
                (
                    "ENOENT",
                    "./scripts/qa.sh <stage>",
                    "512 KiB",
                    "--privileged",
                    ".agents/.qa-evidence.json",
                ),
            ),
            (
                hg_idx,
                (
                    "ppa:sinfallas/stuff",
                    "0009_v032_indexes_and_cleanup",
                    "FOR NO KEY UPDATE",
                    "_try_insert_revoked_jti",
                    "64:ff9b::/96",
                    "UMask=0022",
                    "10",
                    "12",
                ),
            ),
            (
                hg_arch,
                (
                    "0001..0009",
                    "73/73",
                    "HOSTGRID_RELAY_MAX_CACHE_BYTES",
                    "HOSTGRID_RELAY_MAX_CACHE_MB",
                    "HOSTGRID_NGINX_AUTH_RATE_PER_MIN",
                    "ROLE_GRANTS_SQL",
                    "WORM_VERIFY_SQL",
                    "skipped_ssrf",
                    "locked_at",
                ),
            ),
            (
                hg_patch,
                (
                    "UMask=0022",
                    "var/cache/libdnf5",
                    "apt-mark hold",
                    "pkg=ver",
                    "umountfs",
                    "POST /api/v1/bundles/register",
                ),
            ),
            (
                hg_sec,
                (
                    "_try_insert_revoked_jti",
                    "QrCodeSvg.tsx",
                    "64:ff9b::/96",
                    "ascii_host",
                    "FOR NO KEY UPDATE",
                    "POST /api/v1/bundles/register",
                ),
            ),
            (
                hg_qs,
                (
                    "ppa:sinfallas/stuff",
                    "hostgrid-agent",
                    "hostgrid-relay",
                    "HOSTGRID_RELAY_MAX_CACHE_MB",
                    "0001..0009",
                    "10/12/7",
                    "test_property_based_l14.py",
                ),
            ),
            (dev_idx, ("ppa:sinfallas/stuff", "hostgrid-agent", "hostgrid-relay")),
            (dev_rel, ("hostgrid-{agent,relay}", "ppa:sinfallas/stuff")),
            (dl, ("hostgrid-agent", "hostgrid-relay", "ppa:sinfallas/stuff")),
        )
        forbidden = (
            "v1.2.0",
            "v3.0.1",
            "v1.1.0",
            "v3.30.1",
            "v0.3.3",
            "package-linux",
            "docs/specs/",
        )
        for text, required in checks:
            assert all(tok in text for tok in required)
            assert all(bad not in text for bad in forbidden)
        assert ".deb`/`.rpm" not in hg_qs
        assert ".deb`/`.rpm" not in hg_idx
        assert ".deb`/`.rpm" not in dl


def test_2026_12_31_proposals_wave_en_es_evergreen_parity() -> None:
    """Evergreen EN/ES parity for QA-11X SSH runner/handoff, Ops-11X multi-arch/convergence, NPM MCP, Proxmox MCP + live lab, and mygit."""
    forbidden = (
        "v3.31.0",
        "v3.32.0",
        "v3.32.1",
        "v1.6.1",
        "v1.4.3",
        "v2.6.1",
        "v2.1.1",
        "v1.2.1",
        "v3.0.1",
        "v1.3.0",
        "8b5751ca",
        "cbf832d4",
        "docs/specs/",
    )
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        qa_core = (docs_root / "qa-11x" / "repos" / "qa-11x.md").read_text(
            encoding="utf-8"
        )
        qa_lab = (docs_root / "qa-11x" / "repos" / "qa-11x-lab.md").read_text(
            encoding="utf-8"
        )
        qa_sec = (docs_root / "qa-11x" / "security.md").read_text(encoding="utf-8")
        qa_best = (
            docs_root / "qa-11x" / "secure-coding-and-best-practices.md"
        ).read_text(encoding="utf-8")
        qa_trouble = (docs_root / "qa-11x" / "docker-troubleshooting.md").read_text(
            encoding="utf-8"
        )
        wf_sdd = (docs_root / "development" / "workflow-and-sdd.md").read_text(
            encoding="utf-8"
        )
        qa_tools = (docs_root / "mcp" / "qa-11x-tools.md").read_text(encoding="utf-8")
        arch_sk = (docs_root / "mcp" / "skills" / "qa-11x-architect.md").read_text(
            encoding="utf-8"
        )
        conv_sk = (
            docs_root / "mcp" / "skills" / "qa-11x-convergence-loop.md"
        ).read_text(encoding="utf-8")
        vibe_sk = (docs_root / "mcp" / "skills" / "qa-11x-vibe-rescue.md").read_text(
            encoding="utf-8"
        )
        cert_sk = (
            docs_root / "mcp" / "skills" / "qa-11x-docker-certifier.md"
        ).read_text(encoding="utf-8")
        ops_pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        ops_bp = (docs_root / "ops-11x" / "blueprints.md").read_text(encoding="utf-8")
        ops_eng = (docs_root / "ops-11x" / "engine-and-rules.md").read_text(
            encoding="utf-8"
        )
        ops_mcp = (docs_root / "mcp" / "ops-11x-tools.md").read_text(encoding="utf-8")
        ops_qs = (docs_root / "ops-11x" / "quickstart.md").read_text(encoding="utf-8")
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        npm_sec = (
            docs_root / "nginx-proxy-manager-mcp" / "guardrails-secops-and-docs.md"
        ).read_text(encoding="utf-8")
        npm_tools = (
            docs_root / "nginx-proxy-manager-mcp" / "tools-and-profiles.md"
        ).read_text(encoding="utf-8")
        npm_cli = (
            docs_root / "nginx-proxy-manager-mcp" / "setup-http-and-cli.md"
        ).read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_cis = (docs_root / "proxmox-mcp" / "cis-cve-and-migration.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        mg_sec = (docs_root / "mygit" / "reference" / "testing-security.md").read_text(
            encoding="utf-8"
        )
        mg_rel = (
            docs_root / "mygit" / "guides" / "releases-and-worktrees.md"
        ).read_text(encoding="utf-8")
        mg_mir = (docs_root / "mygit" / "guides" / "mirroring.md").read_text(
            encoding="utf-8"
        )

        checks = (
            (
                qa_core,
                ("§4.42", "remoteRunner", "[CHANGELOG-DETAIL-01]", "--write-handoff"),
            ),
            (qa_sec, ("§4.42", "QA_REMOTE_RUNNER_*", "remote_host", "tar -tvzf")),
            (
                qa_best,
                ("[CHANGELOG-DETAIL-01]", "QA_11X_HANDOFF.md", "Why / Root cause"),
            ),
            (qa_trouble, ("QA_REMOTE_RUNNER_MODE=ssh", "slot-0.lock", "tar -tvzf")),
            (
                wf_sdd,
                ("[CHANGELOG-DETAIL-01]", "QA_11X_HANDOFF.md", "Why / Root cause"),
            ),
            (
                qa_tools,
                ("QA_REMOTE_RUNNER_*", "remote_runner", "[CHANGELOG-DETAIL-01]"),
            ),
            (arch_sk, ("16-harness-tools-and-worktrees.md", "QA_11X_HANDOFF.md")),
            (
                conv_sk,
                (
                    "initial_commit_sha",
                    "--write-handoff",
                    "QA_11X_HANDOFF.md",
                    "HUNK_HEADER_RE",
                    "TRIVIAL_BARE_IDENT_RE",
                    "hunks[]",
                    "git show <commit>:<rel>",
                ),
            ),
            (
                qa_lab,
                (
                    "ops-11x version --json",
                    "08-v210-security-hardening-and-round1-contracts",
                    "07-provision-guest",
                    "`41`",
                ),
            ),
            (vibe_sk, ("QA_11X_HANDOFF.md", "chore(qa-11x)")),
            (cert_sk, ("QA_REMOTE_RUNNER_*", "slot-0.lock", "remote_runner")),
            (
                ops_pkg,
                (
                    "USE_SUDO_EXEC=auto",
                    "visudo-rs",
                    "/usr/lib/tmpfiles.d/ops-11x.conf",
                    "usermod -p '*'",
                ),
            ),
            (
                ops_bp,
                (
                    "REQ-087",
                    "http://127.0.0.1:8428/health",
                    "ubuntu-24.04",
                    "aws_rds_cluster_instance",
                ),
            ),
            (
                ops_eng,
                (
                    "_fs_safe.py",
                    "_gitlab_gates.py",
                    "GREENMASK_SHA256_ARM64",
                    "linux/arm64",
                ),
            ),
            (ops_mcp, ("autoSelectFamily", "AbortSignal.timeout", "RFC 2765")),
            (
                ops_qs,
                (
                    "linux/arm64",
                    "scripts/build-base-ops-11x.sh",
                    "buildkit-qemu-aarch64",
                    "8/8",
                ),
            ),
            (
                labs,
                (
                    "08-v210-security-hardening-and-round1-contracts",
                    "./harness/run-lab.sh live",
                    "verify-live.mjs",
                    "live-e2e-selftest.mjs",
                ),
            ),
            (
                npm_sec,
                (
                    "REQ-012",
                    "SAFE_MODE_REQUIRED",
                    "STREAM_PROTOCOL",
                    "normalizeApiPath",
                    "PUBKEY_OVERRIDE_FORBIDDEN",
                    "27",
                ),
            ),
            (
                npm_tools,
                ("SAFE_MODE_REQUIRED", "assertEffectiveStreamProtocols", "REQ-012"),
            ),
            (
                npm_cli,
                (
                    "allowDual",
                    "createNdjsonAuditSink",
                    "make qa-chaos",
                    "propertiesAndFuzz.test.ts",
                    "22",
                ),
            ),
            (px_tools, ("assertPlanGuestBinding", "/disks/wipedisk", "moveto")),
            (px_cis, ("PVE-HA-03", "cluster_nodes", "<= 8")),
            (
                px_dep,
                (
                    "validateTargetUrlPreDns",
                    "auditSink.close()",
                    "./harness/run-lab.sh live",
                ),
            ),
            (
                mg_sec,
                (
                    "64:ff9b::/96",
                    "RFC 2765",
                    "parse_api_bool",
                    "LocalBareProvider",
                    "O_NONBLOCK",
                    "configured_token_envs",
                ),
            ),
            (
                mg_rel,
                ("git ls-remote --heads --tags", "git_timeout_sec", "ai_views.py"),
            ),
            (mg_mir, ("visibility_mismatch", "remotes.py", "MYGIT_CONFIG")),
        )
        for text, required in checks:
            assert all(tok in text for tok in required)
            assert all(bad not in text for bad in forbidden)


def test_2027_01_01_proposals_wave_en_es_evergreen_parity() -> None:
    """2027-01-01 proposals wave: 177 MCP tools, 17 Ops-11X repos, PDM 1.0 GA + guest blueprints, MikroTik guided group_by/mTLS/waves, NPM batch audit + lab, Docker Hub SBOM diff + OCI v1.1, and Launchpad PPA Waves 3-4 hardening EN/ES evergreen parity."""
    forbidden = (
        "docs/specs/",
        "v3.2.0",
        "v3.1.1",
        "v1.3.0",
        "v2.2.0",
        "2.1.2-3",
        "0.3.3-3",
    )
    for docs_root in (DOCS_ROOT, DOCS_ES_ROOT):
        dev_idx = (docs_root / "development" / "index.md").read_text(encoding="utf-8")
        labs = (docs_root / "development" / "laboratories.md").read_text(
            encoding="utf-8"
        )
        mk_tools = (docs_root / "mikrotik-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        mk_cis = (docs_root / "mikrotik-mcp" / "cis-cve-and-drift.md").read_text(
            encoding="utf-8"
        )
        mk_cli = (docs_root / "mikrotik-mcp" / "setup-http-and-cli.md").read_text(
            encoding="utf-8"
        )
        px_idx = (docs_root / "proxmox-mcp" / "index.md").read_text(encoding="utf-8")
        px_tools = (docs_root / "proxmox-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        px_dep = (docs_root / "proxmox-mcp" / "deployment-and-semaphore.md").read_text(
            encoding="utf-8"
        )
        npm_tools = (
            docs_root / "nginx-proxy-manager-mcp" / "tools-and-profiles.md"
        ).read_text(encoding="utf-8")
        dh_idx = (docs_root / "dockerhub-mcp" / "index.md").read_text(encoding="utf-8")
        dh_tools = (docs_root / "dockerhub-mcp" / "tools-and-profiles.md").read_text(
            encoding="utf-8"
        )
        ops_pkg = (docs_root / "ops-11x" / "packaging-launchpad.md").read_text(
            encoding="utf-8"
        )
        hg_qs = (docs_root / "hostgrid" / "quickstart-and-deployment.md").read_text(
            encoding="utf-8"
        )
        myapt_idx = (docs_root / "myapt" / "index.md").read_text(encoding="utf-8")
        mygit_inst = (
            docs_root / "mygit" / "getting-started" / "installation.md"
        ).read_text(encoding="utf-8")
        qa_fs = (docs_root / "qa-11x" / "repos" / "qa-11x-fleet-sync.md").read_text(
            encoding="utf-8"
        )
        qa_hub = (docs_root / "qa-11x" / "repos" / "qa-11x-hub.md").read_text(
            encoding="utf-8"
        )
        qa_cb = (
            docs_root / "qa-11x" / "repos" / "qa-11x-compliance-bundle.md"
        ).read_text(encoding="utf-8")

        checks = (
            (
                dev_idx,
                (
                    "`17`",
                    "mcp-nginx-proxy-manager-lab",
                    "scripts/pre_release_guard.py",
                    "LIC-ISO",
                    "85/85",
                ),
            ),
            (
                labs,
                (
                    "mcp-nginx-proxy-manager-lab",
                    "PDM 1.0 GA",
                    "tombstones",
                    "SBOM",
                    "85/85",
                ),
            ),
            (
                mk_tools,
                (
                    "mikrotik_plan_maintenance_waves",
                    "group_by",
                    "summary_only",
                    "CANONICAL_SINGLETON_MENUS",
                    "SAFE_NON_SCRIPT_MENU_ATTRS",
                    "`30`",
                ),
            ),
            (mk_cis, ("CIS-1.16", "CIS-3.10")),
            (
                mk_cli,
                (
                    "MIKROTIK_TLS_CLIENT_CERT_FILE",
                    "MCP_HTTP_JWT_JWKS_URL",
                    "--approval-mode",
                ),
            ),
            (px_idx, ("pdmCollector.ts", "PDMAPIToken", "`30`")),
            (px_tools, ("proxmox_export_guest_blueprint", "`30`")),
            (px_dep, ("export-blueprint", "guest-blueprint-v1")),
            (npm_tools, ("npm_batch_fleet_audit", "`40`", "`25`")),
            (dh_idx, ("DOCKERHUB_OCI_EXTRA_REGISTRIES", "`37`")),
            (
                dh_tools,
                (
                    "hub_diff_sbom_attestations",
                    "`37`",
                    "`20`",
                ),
            ),
            (
                ops_pkg,
                (
                    "/usr/lib/ops-11x/",
                    "/var/lib/ops-11x",
                    "ops-deploy.authorized_keys",
                    "OPS11X_DEPLOY_TIMEOUT",
                ),
            ),
            (hg_qs, ("/usr/share/hostgrid-relay/relay.env.example", "UMask=0022")),
            (
                myapt_idx,
                ("Multi-Arch: foreign", 'dpkg-statoverride --root="${DPKG_ROOT}"'),
            ),
            (mygit_inst, ("Multi-Arch: foreign", "python3-pytest <!nocheck>")),
            (qa_fs, ("tarball_mode=1", "QA11X_COSIGN_BIN")),
            (qa_hub, ("guard_non_root_host", "--allow-insecure-http")),
            (qa_cb, ("pwd -P", "QA11X_COSIGN_BIN")),
        )
        for text, required in checks:
            assert all(tok in text for tok in required), (
                f"Missing token in check: {required}"
            )
            assert all(bad not in text for bad in forbidden)
