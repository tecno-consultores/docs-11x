# `myapt` CLI Overview

**Token-efficient, parallel, zero-dependency APT CLI for AI coding agents and Ops-11X Debian / Ubuntu / Proxmox LXC provisioning.**

- **Repository:** [`tecno-consultores/myapt`](https://github.com/tecno-consultores/myapt) · **Releases:** [GitHub Releases](https://github.com/tecno-consultores/myapt/releases/latest)
- **Distribution:** Exclusive `.deb` (`Architecture: all`) via Launchpad PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (Ubuntu `24.04` `noble` & `26.04` `resolute`, Guard `G5`; runnable on Debian `12+` / Proxmox `8+` with Python `>= 3.11`; zero PyPI or `.pyz` builds)
- **Ground-Truth Lab:** [`tecno-consultores/myapt-lab`](https://github.com/tecno-consultores/myapt-lab) (`QA-LAB-11X-STD`, `6` scenario groups `A–F`, Zero-Footprint SHA-256)
- **Family & License:** **Ops-11X** (`MIT` zone) — the APT sibling of [`mygit`](../mygit/index.md) and the Day-0/Day-1 provisioning complement to [`HostGrid`](../hostgrid/index.md) (Day-2 governed fleet patching, `GPL-3.0-only`, zero shared code)

---

## 1. Why `myapt`?

Raw `apt` / `apt-get` / `add-apt-repository` workflows burn thousands of context-window tokens with `dpkg` noise, hang on interactive `debconf`/`needrestart` prompts in headless containers, and pull heavy dependency chains (`aria2`, `software-properties-common`, `gnupg`) into minimal Linux hosts and Proxmox LXC containers. `myapt` solves all four problems in pure Python `>= 3.11` stdlib:

| Capability | Architectural Guarantee |
| :--- | :--- |
| **Pure Python `3.11+` Stdlib (`dependencies = []`)** | Zero third-party Python dependencies and zero reliance on `aria2`, `software-properties-common`, or `gnupg`. Packaged as a single `Architecture: all` `.deb` with `/etc/myapt/config.toml` (`0644`), `/var/log/myapt` (`0750`), and `0` `debconf` prompts. |
| **Dual-UX Agent-First (`Pass-Quiet / Fail-Verbose`)** | Ultra-compact `3–6` line human summary by default (zero raw `dpkg` dump on success; full logs rotated under `/var/log/myapt/` `0640`), minified `--json` / `MYAPT_JSON=1` (`schema_version: "1.0"`), `--quiet-ok` (`<= 512 B`), deterministic `--max-bytes` truncation (`truncated: true`), and single-call provisioning via `myapt install --update --clean <pkgs...>`. |
| **Parallel Stdlib Downloader + Same-FS Atomic Staging** | Resolves URIs via `apt-get -o Acquire::ForceHash=sha256 --print-uris`, downloads concurrently with optional HTTP `Range` chunking (`>= 2 MiB`, automatic `200 OK` fallback), stages in `/var/cache/apt/archives/.myapt-staging-<pid>/` (`0700`, same filesystem to avoid `EXDEV`, never touching `partial/`), verifies size and `SHA-256`/`SHA-512`, `chmod 0644` + atomic `os.replace()`, supports RFC1918 LAN mirrors/proxies (`split=1`), and falls back automatically to `apt-native` when `auth.conf.d` or weak hashes are detected. |
| **Native DEB822 PPA & Repo Manager (Pure-Stdlib OpenPGP v4)** | Probes `HEAD dists/<suite>/Release` (`200 OK`), tries configurable Debian/Proxmox fallback order (`["focal", "jammy", "noble"]`), checks local `dpkg` `zstd` support, validates RFC 4880 ASCII Armor + CRC-24 + primary Tag 6 v4 SHA-1 fingerprint in pure Python stdlib before writing `/etc/apt/keyrings/myapt-*.asc` and `/etc/apt/sources.list.d/myapt-*.sources` (`0644`, `Signed-By:`, never `Trusted: yes`). |
| **DevSecOps Guardrails & HostGrid Day-2 Boundary** | `shell=False`, strict Debian package regex, `O_NOFOLLOW` + world-writable rejection on `/etc/myapt/config.toml`, differentiated anti-SSRF, proxy credential redaction, `MYAPT_READ_ONLY=1`, fail-fast non-root (`euid != 0`), unexpected-removal & protected-package blocks, and automatic `/etc/hostgrid/agent.json` detection (`OPS-DEPLOY-GATE-01`). |

---

## 2. Installation & Day-0 LXC Bootstrap

`myapt` is distributed exclusively as a signed Debian `.deb` package on Launchpad PPA [`ppa:sinfallas/stuff`](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) (Ubuntu `24.04` `noble` & `26.04` `resolute`, Guard `G5`):

### Existing Ubuntu Host (with `ppa:sinfallas/stuff` configured)

```bash
sudo apt-get update
sudo apt-get install -y myapt
myapt context --json
myapt doctor --json
```

### Day-0 Proxmox LXC / Minimal Container Strategies

1. **Pre-Baked Base LXC Template (Recommended):** Include `ppa:sinfallas/stuff`, `myapt`, and `mygit` in your minimal base template so cloned LXCs immediately run single-call `myapt install --update --clean <pkgs...> --quiet-ok --json`.
2. **Virgin LXC Bootstrap:** Add the `ppa:sinfallas/stuff` DEB822 `.sources` + keyring once, run `DEBIAN_FRONTEND=noninteractive apt-get -qq update && apt-get -qq install -y myapt`, and manage every subsequent package, Launchpad PPA, and third-party HTTPS repository (Docker, PostgreSQL, NodeSource, PHP) exclusively through `myapt`.

---

## 3. Quality & Verification Standard (`QA-11X` Enterprise)

- **Static & Type Gates:** `ruff` (`C901 <= 5`, `PLR0913 <= 4`, `PLR0911 <= 4`), `mypy --strict`, `radon cc/mi` 100% Grade A, `bandit` (`0` findings), `shellcheck` / `shfmt` (`0` findings), and `lintian` (`0` errors on offline Ubuntu `noble` `.deb` packaging).
- **Test Pyramid:** Rule Zero non-root Docker unit suite (`>= 95%` branch coverage), unmocked offline integration tests against a real local `.deb` repository + isolated `dpkg` (`--network none`), mutation testing (`mutmut`, `MSI >= 85%` across safety, OpenPGP, anti-SSRF, downloader, planner, and config modules), and independent Ground-Truth laboratory [`myapt-lab`](../development/laboratories.md) (`QA-LAB-11X-STD`, Zero-Footprint SHA-256, `--json <= 2 KB`).

Next: [Commands, Dual-UX, Security & HostGrid Boundary](commands.md) · [Launchpad `.deb` Packaging](../ops-11x/packaging-launchpad.md) · [`mygit` CLI Overview](../mygit/index.md) · [HostGrid Governed Patching](../hostgrid/patching-and-governance.md).
