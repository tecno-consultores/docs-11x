# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Evergreen documentation rules forbidding volatile version, digest, and SHA pins."""

from __future__ import annotations

import re

from scripts.brand_rules import Finding

_EVERGREEN_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"(?:\bsha256:[0-9a-f]{8,64}\b|\b(?=[0-9a-f]*[0-9])[0-9a-f]{64}\b)",
            re.IGNORECASE,
        ),
        "Hardcoded OCI/artifact sha256 digest forbidden (use @sha256:<DIGEST> placeholder)",
    ),
    (
        re.compile(
            r"(?:@sinfallas/[a-z0-9-]+@v?\d+\.\d+\.\d+"
            r"|sinfallas/[a-z0-9_{},-]+:v?\d+\.\d+\.\d+"
            r"|\b(?:ops-11x|mygit-cli|hostgrid-(?:agent|relay|server|web)"
            r"|qa-11x(?:-[a-z-]+)?)\s*(?:==|@|:)\s*v?\d+\.\d+\.\d+"
            r"|\b(?:hostgrid-(?:agent|relay)|ops-11x-(?:target|runner)-host)"
            r"\s+v?\d+\.\d+\.\d+"
            r"|io\.github\.(?:tecno-consultores|sinfallas)/[a-z0-9-]+@v?\d+\.\d+\.\d+"
            r"|github\.com/(?:tecno-consultores|sinfallas)/[A-Za-z0-9_.-]+"
            r"(?:/releases/tag/|\.git@)v?\d+\.\d+\.\d+)",
            re.IGNORECASE,
        ),
        "Volatile 11X package, image, registry, or release-tag SemVer pin forbidden",
    ),
    (
        re.compile(
            r"(?:@\s*`?(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}`?\b"
            r"|\(\s*`?(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}`?\s*\)"
            r"|\b(?:Git|commit)\s+`?(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}`?\b)"
        ),
        "Volatile Git commit SHA reference forbidden in evergreen docs",
    ),
    (
        re.compile(
            r"(?:\b(?:QA-11X|Ops-11X|HostGrid|mygit|myapt|Proxmox\s+MCP|MikroTik\s+MCP"
            r"|Nginx\s+Proxy\s+Manager\s+MCP|Docker\s+Hub\s+MCP|hostgrid-mcp"
            r"|mcp-proxmox-rest|mcp-mikrotik-rest|mcp-nginx-proxy-manager"
            r"|mcp-dockerhub-rest|mcp-ops-11x|mcp-qa-11x"
            r"|qa-11x(?:-[a-z-]+)?|ops-11x-lab|hostgrid-lab|mygit-lab|myapt-lab"
            r"|mcp-proxmox-lab|mcp-mikrotik-lab|mcp-dockerhub-lab)(?:\*\*|`|\])?"
            r"(?:\s*\(\s*(?:\*\*|`)?|\s+(?:\*\*|`)?)v\d+\.\d+\.\d+"
            r"|\*\*(?:Version|Versi[oó]n):\*\*\s*`?v\d+\.\d+\.\d+)",
            re.IGNORECASE,
        ),
        "Volatile 11X project version badge forbidden in evergreen docs",
    ),
    (
        re.compile(
            r"github\.com/(?:tecno-consultores|sinfallas)/[A-Za-z0-9_.-]+/actions/runs/\d+",
            re.IGNORECASE,
        ),
        "Ephemeral GitHub Actions run URL forbidden in evergreen docs",
    ),
)


def check_evergreen_markdown(raw: str, rel: str) -> list[Finding]:
    """Fail closed when published docs contain volatile digests, SemVer pins, or SHAs."""
    findings: list[Finding] = []
    for pattern, reason in _EVERGREEN_PATTERNS:
        match = pattern.search(raw)
        if match is not None:
            findings.append(
                Finding("DOCS-VAL-EVERGREEN", rel, f"{reason}: {match.group(0)}")
            )
    return findings
