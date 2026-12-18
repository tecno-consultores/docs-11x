# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
"""Unit tests for scripts/run-bash-kcov.py (REQ-007 rootless kcov & Anti-XXE sanitizer)."""

from __future__ import annotations

import importlib.util
import pathlib
import subprocess
import sys
from types import ModuleType

import pytest

KCOV_SCRIPT = (
    pathlib.Path(__file__).resolve().parents[2] / "scripts" / "run-bash-kcov.py"
)


def _load_kcov_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("run_bash_kcov_mod", KCOV_SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_req_007_kcov_wrappers_and_anti_xxe_cobertura(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """REQ-007: Sanitizes benign DOCTYPE, blocks DTD ENTITY, enforces >=95% line-rate."""
    mod = _load_kcov_module()
    runner = mod._prepare_kcov_wrappers()
    assert runner.is_file()
    assert (runner.parent / "kcov-env.sh").is_file()

    # No cobertura.xml raises RuntimeError
    kcov_root = tmp_path / "kcov-bash"
    kcov_root.mkdir()
    real_path = pathlib.Path
    kcov_dir_str = str(runner.parent / "kcov-bash")

    def _patched_path(arg: str) -> pathlib.Path:
        if arg == kcov_dir_str:
            return kcov_root
        return real_path(arg)

    monkeypatch.setattr(mod.pathlib, "Path", _patched_path)
    out_xml = tmp_path / "out" / "bash.xml"
    with pytest.raises(RuntimeError, match=r"No cobertura\.xml"):
        mod._sanitize_and_write_cobertura(out_xml)

    # Anti-XXE rejects <!ENTITY
    merged = kcov_root / "kcov-merged"
    merged.mkdir()
    xml_file = merged / "cobertura.xml"
    xml_file.write_text(
        '<!DOCTYPE x [<!ENTITY a "b">]><coverage line-rate="0.99"/>', encoding="utf-8"
    )
    with pytest.raises(RuntimeError, match="Anti-XXE"):
        mod._sanitize_and_write_cobertura(out_xml)

    # Missing line-rate raises RuntimeError
    xml_file.write_text(
        '<!DOCTYPE coverage SYSTEM "cobertura.dtd"><coverage/>', encoding="utf-8"
    )
    with pytest.raises(RuntimeError, match="Missing line-rate"):
        mod._sanitize_and_write_cobertura(out_xml)

    # Valid cobertura strips DOCTYPE, writes 0600, and parses percentage
    xml_file.write_text(
        '<!DOCTYPE coverage SYSTEM "cobertura.dtd">\n<coverage line-rate="0.986"/>\n',
        encoding="utf-8",
    )
    pct = mod._sanitize_and_write_cobertura(out_xml)
    assert pct == 98.6
    written = out_xml.read_text(encoding="utf-8")
    assert "<!DOCTYPE" not in written
    assert (out_xml.stat().st_mode & 0o777) == 0o600

    # main() returns subprocess failure code or 0/1 based on coverage threshold
    monkeypatch.setattr(
        mod.subprocess,
        "run",
        lambda *_a, **_kw: subprocess.CompletedProcess(["kcov"], 2),
    )
    assert mod.main() == 2

    monkeypatch.setattr(
        mod.subprocess,
        "run",
        lambda *_a, **_kw: subprocess.CompletedProcess(["kcov"], 0),
    )
    monkeypatch.setattr(mod, "_sanitize_and_write_cobertura", lambda _p: 98.6)
    assert mod.main() == 0

    monkeypatch.setattr(mod, "_sanitize_and_write_cobertura", lambda _p: 80.0)
    assert mod.main() == 1
