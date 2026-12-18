#!/usr/bin/env bats
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# REQ-007 & REQ-009: BATS + kcov suite for scripts/run-docs-lab.sh

setup() {
  REPO_ROOT="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  LAB_SH="${REPO_ROOT}/scripts/run-docs-lab.sh"
  TMP_DIR="$(mktemp -d /tmp/docs11x-bats-lab-XXXXXX)"
  STUB_DOCKER="${TMP_DIR}/fake-docker"
  cat >"${STUB_DOCKER}" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
printf 'DOCKER_ARGS:%s\n' "$*"
exit 0
EOF
  chmod 0755 "${STUB_DOCKER}"
}

teardown() {
  rm -rf "${TMP_DIR}"
}

@test "REQ-007 & REQ-009: run-docs-lab.sh prints --help, enforces Rule Zero guards, and invokes offline Docker" {
  [ -x "${LAB_SH}" ]

  run bash "${LAB_SH}" --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"trimodal lab"* ]]

  run bash "${LAB_SH}" --bogus
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"DOCS-CLI-001"* ]]

  QA_MAX_CONCURRENT_CONTAINERS=2 DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${LAB_SH}"
  [ "${status}" -eq 2 ]

  QA_PYTHON_IMAGE="sinfallas/base-python-uv:3.15" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${LAB_SH}"
  [ "${status}" -eq 2 ]

  DOCS11X_DOCKER_BIN="/nonexistent/docker" run bash "${LAB_SH}"
  [ "${status}" -eq 20 ]
  [[ "${output}" == *"DOCS-QA11X-NA-001"* ]]

  DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${LAB_SH}" --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--network none --read-only"* ]]
  [[ "${output}" == *"DOCS11X_LAB_JSON=1"* ]]
  [[ "${output}" == *"/app/tests/lab/run_trimodal_lab.py"* ]]
}
