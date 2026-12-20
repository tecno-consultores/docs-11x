#!/usr/bin/env bats
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# REQ-022: BATS + kcov suite for scripts/build-exports.sh

setup() {
  REPO_ROOT="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  BUILD_SH="${REPO_ROOT}/scripts/build-exports.sh"
  TMP_DIR="$(mktemp -d /tmp/docs11x-bats-exports-XXXXXX)"
  FAKE_ROOT="${TMP_DIR}/repo"
  mkdir -p "${FAKE_ROOT}/website/exporter"

  STUB_DOCKER="${TMP_DIR}/fake-docker"
  cat >"${STUB_DOCKER}" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
if [ "${1:-}" = "image" ] && [ "${2:-}" = "inspect" ]; then
  if [ "${FAKE_IMAGE_MISSING:-0}" = "1" ]; then
    exit 1
  fi
  exit 0
fi
printf 'DOCKER_ARGS:%s\n' "$*"
exit 0
EOF
  chmod 0755 "${STUB_DOCKER}"
}

teardown() {
  rm -rf "${TMP_DIR}"
}

@test "REQ-022: build-exports.sh prints --help and rejects unknown or incomplete CLI flags" {
  [ -x "${BUILD_SH}" ]

  run bash "${BUILD_SH}" --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--build-image"* ]]

  run bash "${BUILD_SH}" --unknown-flag
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"Unknown option"* ]]

  run bash "${BUILD_SH}" --json --lang
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"DOCS-CLI-001"* ]]

  run bash "${BUILD_SH}" --volumes
  [ "${status}" -eq 2 ]

  run bash "${BUILD_SH}" --output-dir
  [ "${status}" -eq 2 ]
}

@test "REQ-022: exercises --build-image, auto-build on missing image, --dry-run, and --json" {
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" \
    run bash "${BUILD_SH}" --build-image
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"Built and smoke-tested exporter image"* ]]

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" \
    run bash "${BUILD_SH}" --build-image --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"status":"PASS"'* ]]
  [[ "${output}" == *'"dry_run":false'* ]]

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" FAKE_IMAGE_MISSING=1 \
    run bash "${BUILD_SH}" --lang en --volumes complete --output-dir site/downloads --dry-run --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--network none --read-only"* ]]
  [[ "${output}" == *"--dry-run"* ]]
  [[ "${output}" == *"--json"* ]]
  [ -d "${FAKE_ROOT}/site/downloads" ]
}
