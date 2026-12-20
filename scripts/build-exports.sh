#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# Hardened offline PDF & ePUB 3 documentation exporter for docs-11x (Rule Zero Docker).
set -euo pipefail

ROOT_DIR="${DOCS11X_REPO_ROOT:-$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)}"
EXPORTER_DIR="${ROOT_DIR}/website/exporter"
DOCKER_BIN="${DOCS11X_DOCKER_BIN:-docker}"
IMAGE="${DOCS11X_EXPORTER_IMAGE:-docs-11x-exporter:local}"
OUTPUT_DIR="site/downloads"
LANG_OPT="all"
VOLUMES_OPT="all"
BUILD_IMAGE_ONLY=0
DRY_RUN=0
JSON_MODE=0
UID_NUM="$(id -u)"
GID_NUM="$(id -g)"

usage() {
  cat <<'EOF'
Usage: ./scripts/build-exports.sh [OPTIONS]

Build deterministic offline PDF (WeasyPrint) and ePUB 3 (Pandoc) manuals into
site/downloads/ inside a hardened non-root read-only --network none container.

Options:
  --lang all|en|es      Language filter (default: all)
  --volumes LIST        Comma-separated volume slugs or 'all' (default: all)
  --output-dir PATH     Output directory relative to repo root (default: site/downloads)
  --build-image         Build local exporter image and run offline smoke test
  --dry-run             Validate safety & Markdown rendering without writing PDF/ePUB
  --json                Emit minified JSON status output
  -h, --help            Show this help message
EOF
}

emit_error() {
  local diag="$1"
  local msg="$2"
  if [ "${JSON_MODE}" -eq 1 ]; then
    printf '{"schema_version":"1.0.0","command":"build-exports.sh","status":"ERROR","exit_code":2,"diagnostic_code":"%s","error":"%s"}\n' "${diag}" "${msg}" >&2
  else
    printf 'Error: %s\n' "${msg}" >&2
  fi
  exit 2
}

emit_ok() {
  local msg="$1"
  if [ "${JSON_MODE}" -eq 1 ]; then
    printf '{"schema_version":"1.0.0","command":"build-exports.sh","status":"PASS","exit_code":0,"diagnostic_code":"DOCS-EXPORT-000","image":"%s","lang":"%s","volumes":"%s","dry_run":%s}\n' "${IMAGE}" "${LANG_OPT}" "${VOLUMES_OPT}" "$([ "${DRY_RUN}" -eq 1 ] && printf 'true' || printf 'false')"
  else
    printf '%s\n' "${msg}"
  fi
}

parse_args() {
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --lang)
        shift
        [ "$#" -gt 0 ] || emit_error "DOCS-CLI-001" "--lang requires all|en|es"
        LANG_OPT="$1"
        ;;
      --volumes)
        shift
        [ "$#" -gt 0 ] || emit_error "DOCS-CLI-001" "--volumes requires a value"
        VOLUMES_OPT="$1"
        ;;
      --output-dir)
        shift
        [ "$#" -gt 0 ] || emit_error "DOCS-CLI-001" "--output-dir requires a path"
        OUTPUT_DIR="$1"
        ;;
      --build-image) BUILD_IMAGE_ONLY=1 ;;
      --dry-run) DRY_RUN=1 ;;
      --json) JSON_MODE=1 ;;
      -h | --help)
        usage
        exit 0
        ;;
      *)
        emit_error "DOCS-CLI-001" "Unknown option: $1"
        ;;
    esac
    shift
  done
}

build_exporter_image() {
  "${DOCKER_BIN}" build -f "${EXPORTER_DIR}/Dockerfile" -t "${IMAGE}" "${EXPORTER_DIR}"
  "${DOCKER_BIN}" run --rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --memory=512m --pids-limit=128 -u "${UID_NUM}:${GID_NUM}" --tmpfs /tmp:size=64M,noexec,nosuid,nodev -e HOME=/tmp -e PYTHONPATH=/app -v "${ROOT_DIR}:/app:ro" "${IMAGE}" --help >/dev/null
}

main() {
  parse_args "$@"
  if [ "${BUILD_IMAGE_ONLY}" -eq 1 ]; then
    build_exporter_image
    emit_ok "Built and smoke-tested exporter image ${IMAGE}"
    exit 0
  fi

  if ! "${DOCKER_BIN}" image inspect "${IMAGE}" >/dev/null 2>&1; then
    build_exporter_image
  fi

  mkdir -p "${ROOT_DIR}/${OUTPUT_DIR}"
  local extra_args=()
  if [ "${DRY_RUN}" -eq 1 ]; then
    extra_args+=(--dry-run)
  fi
  if [ "${JSON_MODE}" -eq 1 ]; then
    extra_args+=(--json)
  fi

  "${DOCKER_BIN}" run --rm --restart=no --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges:true --memory=2g --pids-limit=256 -u "${UID_NUM}:${GID_NUM}" --tmpfs /tmp:size=256M,noexec,nosuid,nodev -e HOME=/tmp -e PYTHONPATH=/app -v "${ROOT_DIR}:/app" -w /app "${IMAGE}" --lang "${LANG_OPT}" --volumes "${VOLUMES_OPT}" --output-dir "${OUTPUT_DIR}" "${extra_args[@]}"
}

main "$@"
