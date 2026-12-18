#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# REQ-007 & REQ-009: Offline trimodal lab (Virgin / Nominal / Degraded) enforcing Rule Zero.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
REPO_ROOT="${DOCS11X_REPO_ROOT:-$(cd "${SCRIPT_DIR}/.." && pwd -P)}"
readonly REPO_ROOT
readonly DOCKER_BIN="${DOCS11X_DOCKER_BIN:-docker}"
readonly QA_PYTHON_IMAGE="${QA_PYTHON_IMAGE:-sinfallas/base-python-uv:3.15@sha256:b7b2fe03853e3e26229d3f61bb0a92ccfae3251b450eb402cd5f9c57e0e530f7}"
readonly QA_MAX_CONCURRENT_CONTAINERS="${QA_MAX_CONCURRENT_CONTAINERS:-1}"
JSON_MODE=0

usage() {
  cat <<'EOF'
Usage: ./scripts/run-docs-lab.sh [--json] [--help]

Runs the offline trimodal lab (Virgin / Nominal / Degraded) inside a serialized
non-root --network none Docker container validating CLI --json budgets and
fail-closed spec/secret/parity/deploy guards.
EOF
}

emit_error() {
  local code="$1"
  local diag="$2"
  local msg="$3"
  printf '{"schema_version":"1.0.0","command":"run-docs-lab.sh","status":"ERROR","exit_code":%s,"diagnostic_code":"%s","error":"%s"}\n' "${code}" "${diag}" "${msg}" >&2
  exit "${code}"
}

parse_args() {
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --json)
        JSON_MODE=1
        ;;
      --help | -h)
        usage
        exit 0
        ;;
      *)
        emit_error 2 "DOCS-CLI-001" "Unknown argument: $1"
        ;;
    esac
    shift
  done
}

assert_guards() {
  if [ "${QA_MAX_CONCURRENT_CONTAINERS}" != "1" ]; then
    emit_error 2 "DOCS-CLI-001" "Rule Zero requires QA_MAX_CONCURRENT_CONTAINERS=1"
  fi
  if ! [[ "${QA_PYTHON_IMAGE}" =~ @sha256:[0-9a-f]{64}$ ]]; then
    emit_error 2 "DOCS-CLI-001" "QA_PYTHON_IMAGE must be pinned by @sha256 digest"
  fi
  if ! command -v "${DOCKER_BIN}" >/dev/null 2>&1; then
    emit_error 20 "DOCS-QA11X-NA-001" "Docker CLI unavailable: ${DOCKER_BIN}"
  fi
}

main() {
  parse_args "$@"
  assert_guards
  local uid_num=""
  local gid_num=""
  uid_num="$(id -u)"
  gid_num="$(id -g)"
  "${DOCKER_BIN}" run --rm --restart=no --init --network none --read-only --cpus=2 --memory=1g --pids-limit=256 --cap-drop=ALL --security-opt=no-new-privileges:true --tmpfs /tmp:size=64M,noexec,nosuid,nodev -u "${uid_num}:${gid_num}" -e HOME=/tmp -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/app -e QA_OFFLINE=1 -e NO_COLOR=1 -e DOCS11X_LAB_JSON="${JSON_MODE}" -v "${REPO_ROOT}:/app:ro" -w /app "${QA_PYTHON_IMAGE}" python3 /app/tests/lab/run_trimodal_lab.py
}

main "$@"
