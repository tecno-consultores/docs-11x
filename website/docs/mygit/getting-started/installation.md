# Installation

## Requirements

- `python3 >= 3.11` (zero external runtime packages required)
- `git`
- `ssh` (for Git SSH transport)
- `gnupg` (optional, for GPG-signed commits and tags via `sup` / `--sign`)

## Ubuntu 24.04 LTS & Ubuntu 26.04 LTS (Native DEB822 Launchpad PPA + `myapt`)

Official `.deb` packages (`Architecture: all`, `Multi-Arch: foreign`, `python3-wheel` + `python3-pytest <!nocheck>` build-deps, version-scoped `< 2.0.0-1` symlink-safe `preinst` with `${DPKG_ROOT}` support, `bash`/`zsh`/`fish` vendor completions, and `groff`-verified manpage) are published on Launchpad at [ppa:sinfallas/stuff](https://launchpad.net/~sinfallas/+archive/ubuntu/stuff) using native DEB822 `.sources` with the pinned OpenPGP v4 fingerprint `6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2` (zero `software-properties-common`, zero `add-apt-repository`):

```bash
sudo install -d -m 0755 /etc/apt/keyrings
curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&search=0x6CBDF4AC1D98F36A67068B77AF4A89A7FBBEBFF2" \
  | sudo tee /etc/apt/keyrings/sinfallas-stuff.asc >/dev/null
printf 'Types: deb\nURIs: https://ppa.launchpadcontent.net/sinfallas/stuff/ubuntu\nSuites: %s\nComponents: main\nSigned-By: /etc/apt/keyrings/sinfallas-stuff.asc\n' \
  "$(. /etc/os-release && printf '%s' "${VERSION_CODENAME}")" \
  | sudo tee /etc/apt/sources.list.d/sinfallas-stuff.sources >/dev/null
sudo apt-get update && sudo apt-get install -y myapt
sudo myapt install mygit
```

Verify the installation:

```bash
mygit --version
```

## PyPI (`mygit-cli`) — Linux & macOS (Windows via WSL2)

Published on PyPI at [mygit-cli](https://pypi.org/project/mygit-cli/) (installs the `mygit` console command). `mygit` targets POSIX systems (`fcntl`, `O_NOFOLLOW`, strict `0600` file permissions) on Linux and macOS; on Windows, run inside **WSL2**:

=== "uv (Recommended)"

    ```bash
    uv tool install mygit-cli
    ```

=== "pipx"

    ```bash
    pipx install mygit-cli
    ```

=== "Ephemeral (`uvx`)"

    ```bash
    uvx --from mygit-cli mygit --help
    ```

=== "pip"

    ```bash
    pip install --user mygit-cli
    ```

## Local Source Checkout or Release Tag

```bash
# Install from a local checkout
pip install --no-build-isolation .

# Run directly via the repository launcher
./mygit --help

# Run as a Python module
PYTHONPATH=src python3 -m mygit --help

# Install a pinned GitHub release tag with pipx
pipx install git+https://github.com/sinfallas/mygit.git
```

## Keeping `mygit` Up to Date

`mygit` detects how it was installed (`uv-tool`, `pipx`, `pip`, `deb-apt`, or `source`) and protects system packages from accidental mutation:

```bash
# Read-only version check against PyPI
mygit upgrade --check

# Upgrade PyPI-managed installs (uv tool, pipx, or pip)
mygit upgrade

# Non-interactive upgrade (requires explicit confirmation flag)
mygit upgrade --yes --json
```

!!! info "Debian / Ubuntu PPA Packages"
    When `mygit` is installed via `.deb` / `apt`, `mygit upgrade` never mutates system packages and prints the exact manual upgrade command instead:
    ```bash
    sudo apt update && sudo apt upgrade mygit
    ```

### Passive Interactive Update Notice

Interactive human TTY runs display at most one cached (24-hour positive / 1-hour negative cache on network errors at `$XDG_CACHE_HOME/mygit/update-check.json`, default `~/.cache/mygit/update-check.json`, mode `0600`) single-line notice on `stderr` when a newer PyPI release is published.

Update checks are **automatically disabled** (zero HTTP calls, zero extra output) whenever any of the following hold:

- `--json` is passed
- `stderr` / `stdin` is non-TTY
- `CI` environment variable is set
- `MYGIT_READ_ONLY=1` or `[safety].read_only = true` is set (`mygit upgrade` also enforces `MYGIT_READ_ONLY=1` with exit code `6` before any outbound PyPI request)
- `MYGIT_NO_UPDATE_CHECK=1` is set
