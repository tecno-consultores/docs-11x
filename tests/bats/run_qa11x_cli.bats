#!/usr/bin/env bats
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# REQ-007: BATS + kcov suite for Pure Thin-Repo wrapper scripts/run-qa11x-cli.sh

setup() {
  REPO_ROOT="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  QA_CLI="${REPO_ROOT}/scripts/run-qa11x-cli.sh"
  TMP_DIR="$(mktemp -d /tmp/docs11x-bats-qa11x-cli-XXXXXX)"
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

@test "REQ-007: run-qa11x-cli.sh prints --help and enforces Rule Zero guards" {
  [ -x "${QA_CLI}" ]

  run bash "${QA_CLI}" --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"@sinfallas/mcp-qa-11x@3.24.0"* ]]

  run bash "${QA_CLI}"
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"DOCS-CLI-001"* ]]

  run bash "${QA_CLI}" --prefetch-dir
  [ "${status}" -eq 2 ]

  DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" --prefetch-dir "../escape"
  [ "${status}" -eq 2 ]

  QA_MAX_CONCURRENT_CONTAINERS=2 DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" audit
  [ "${status}" -eq 2 ]

  QA_NODE_IMAGE="sinfallas/base-node-ionic:latest" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" audit
  [ "${status}" -eq 2 ]

  DOCS11X_DOCKER_BIN="/nonexistent/docker-bin" run bash "${QA_CLI}" audit
  [ "${status}" -eq 20 ]
  [[ "${output}" == *"DOCS-QA11X-NA-001"* ]]
}

@test "REQ-007: resolves offline upstream, CLI cache, --prefetch-dir (pnpm), online pnpm dlx, and fail-closed offline" {
  local upstream="${TMP_DIR}/upstream"
  mkdir -p "${upstream}/mcp-server/dist"
  printf '// stub\n' >"${upstream}/mcp-server/dist/index.js"

  QA11X_UPSTREAM_DIR="${upstream}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" \
    run bash "${QA_CLI}" audit --mode security --project-path /app
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--network none"* ]]
  [[ "${output}" == *"/qa11x-upstream/mcp-server/dist/index.js"* ]]

  local cache_dir="${TMP_DIR}/cli-cache"
  mkdir -p "${cache_dir}/node_modules/@sinfallas/mcp-qa-11x/dist"
  printf '// stub\n' >"${cache_dir}/node_modules/@sinfallas/mcp-qa-11x/dist/index.js"

  QA11X_UPSTREAM_DIR="${TMP_DIR}/absent" QA11X_CLI_CACHE_DIR="${cache_dir}" \
    DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" certify --project-path /app --offline
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"/qa11x-cli/node_modules/@sinfallas/mcp-qa-11x/dist/index.js"* ]]

  local prefetch_dir="${TMP_DIR}/prefetch"
  DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" --prefetch-dir "${prefetch_dir}"
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"pnpm add --dir /qa11x-cli --ignore-scripts @sinfallas/mcp-qa-11x@3.24.0"* ]]
  [[ "${output}" == *"pnpm_config_store_dir=/tmp/.pnpm-store"* ]]
  [[ "${output}" == *"pnpm_config_ignore_scripts=true"* ]]
  [[ "${output}" != *" npm "* ]]
  [[ "${output}" != *" npx "* ]]

  QA11X_UPSTREAM_DIR="${TMP_DIR}/absent" QA11X_CLI_CACHE_DIR="" QA_OFFLINE=0 \
    DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" doctor
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"pnpm dlx --yes @sinfallas/mcp-qa-11x@3.24.0 doctor"* ]]
  [[ "${output}" != *" npm "* ]]
  [[ "${output}" != *" npx "* ]]

  QA11X_UPSTREAM_DIR="${TMP_DIR}/absent" QA11X_CLI_CACHE_DIR="" QA_OFFLINE=1 \
    DOCS11X_DOCKER_BIN="${STUB_DOCKER}" run bash "${QA_CLI}" certify --project-path /app
  [ "${status}" -eq 20 ]
  [[ "${output}" == *"DOCS-QA11X-NA-001"* ]]
}
