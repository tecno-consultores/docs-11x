#!/usr/bin/env bats
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Tecno Consultores
# REQ-006, REQ-009, REQ-010, REQ-057, REQ-059: BATS + kcov suite for scripts/deploy-cloudflare.sh

setup() {
  REPO_ROOT="$(cd "${BATS_TEST_DIRNAME}/../.." && pwd)"
  DEPLOY_SH="${REPO_ROOT}/scripts/deploy-cloudflare.sh"
  TMP_DIR="$(mktemp -d /tmp/docs11x-bats-deploy-XXXXXX)"
  FAKE_ROOT="${TMP_DIR}/repo"
  mkdir -p "${FAKE_ROOT}/site/es" "${FAKE_ROOT}/website/docs" "${FAKE_ROOT}/website/deployer" "${FAKE_ROOT}/functions"
  printf 'name = "docs-11x"\n' >"${FAKE_ROOT}/wrangler.toml"
  printf 'export async function onRequest(ctx) { return ctx.next(); }\n' >"${FAKE_ROOT}/functions/_middleware.ts"
  printf '/*\n  X-Frame-Options: DENY\n' >"${FAKE_ROOT}/website/docs/_headers"
  printf '{"version":1,"include":["/*"],"exclude":["/assets/*"]}\n' >"${FAKE_ROOT}/website/docs/_routes.json"
  local f=""
  for f in index.html es/index.html _headers _routes.json llms.txt llms-full.txt sitemap.xml es/sitemap.xml; do
    printf 'ok\n' >"${FAKE_ROOT}/site/${f}"
  done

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

@test "REQ-006: deploy-cloudflare.sh prints --help and rejects unknown or incomplete CLI flags" {
  [ -x "${DEPLOY_SH}" ]

  run bash "${DEPLOY_SH}" --help
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--dry-run"* ]]

  run bash "${DEPLOY_SH}" --unknown-flag
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"Unknown option"* ]]

  run bash "${DEPLOY_SH}" --json --branch
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"DOCS-CLI-001"* ]]

  run bash "${DEPLOY_SH}" --project-name
  [ "${status}" -eq 2 ]

  run bash "${DEPLOY_SH}" --env-file
  [ "${status}" -eq 2 ]
}

@test "REQ-006 & REQ-010: enforces 0600 env permissions and rejects missing site/ artifacts" {
  local bad_env="${TMP_DIR}/bad.env"
  printf 'CLOUDFLARE_API_TOKEN="dummy-token-01"\nCLOUDFLARE_ACCOUNT_ID='\''dummy-acc-01'\''\n' >"${bad_env}"
  chmod 0644 "${bad_env}"

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run --env-file "${bad_env}"
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"Insecure permissions"* ]]

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run --env-file "${TMP_DIR}/absent.env"
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"Env file not found"* ]]

  chmod 0600 "${bad_env}"
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run --preview --branch staging --project-name docs-11x --env-file "${bad_env}" --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"status":"PASS"'* ]]
  [[ "${output}" == *'"dry_run":true'* ]]

  # Auto-detected .env.cloudflare in repo root
  cp "${bad_env}" "${FAKE_ROOT}/.env.cloudflare"
  chmod 0600 "${FAKE_ROOT}/.env.cloudflare"
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"[DRY-RUN]"* ]]

  # Missing required site artifact fails with exit 2
  rm -f "${FAKE_ROOT}/site/es/sitemap.xml"
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"missing or empty"* ]]

  # REQ-057 & REQ-059: Missing _routes.json or functions/_middleware.ts fails closed with exit 2
  printf 'ok\n' >"${FAKE_ROOT}/site/es/sitemap.xml"
  rm -f "${FAKE_ROOT}/site/_routes.json"
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"_routes.json"* ]]

  printf '{"version":1}\n' >"${FAKE_ROOT}/site/_routes.json"
  rm -f "${FAKE_ROOT}/functions/_middleware.ts"
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" run bash "${DEPLOY_SH}" --dry-run
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"_middleware.ts"* ]]
}

@test "REQ-006 & REQ-009: exercises --build-image, --build, placeholder guards, and hardened read-only deploy" {
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" \
    run bash "${DEPLOY_SH}" --build-image
  [ "${status}" -eq 0 ]
  [[ "${output}" == *"--network none --read-only"* ]]

  # Placeholder token/account fail closed
  DOCS11X_REPO_ROOT="${FAKE_ROOT}" CLOUDFLARE_API_TOKEN="<your-cloudflare-pages-api-token>" \
    CLOUDFLARE_ACCOUNT_ID="dummy-account-123" run bash "${DEPLOY_SH}" --production
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"CLOUDFLARE_API_TOKEN"* ]]

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" CLOUDFLARE_API_TOKEN="dummy-token-value-1234" \
    CLOUDFLARE_ACCOUNT_ID="<your-cloudflare-account-id>" run bash "${DEPLOY_SH}" --production
  [ "${status}" -eq 2 ]
  [[ "${output}" == *"CLOUDFLARE_ACCOUNT_ID"* ]]

  # Full deploy via auto-loaded 0600 .env.cloudflare + --build + --with-exports + missing image rebuild
  local good_env="${FAKE_ROOT}/.env.cloudflare"
  printf 'CLOUDFLARE_API_TOKEN="fake-token-live-test"\nCLOUDFLARE_ACCOUNT_ID='\''fake-acc-live-test'\''\n' >"${good_env}"
  chmod 0600 "${good_env}"
  rm -f "${FAKE_ROOT}/site/_headers" "${FAKE_ROOT}/site/_routes.json"
  mkdir -p "${FAKE_ROOT}/scripts" "${FAKE_ROOT}/site/downloads"
  printf 'ok\n' >"${FAKE_ROOT}/site/downloads/SHA256SUMS.txt"
  printf '{}\n' >"${FAKE_ROOT}/site/downloads/manifest.json"
  cat >"${FAKE_ROOT}/scripts/build-exports.sh" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
  chmod 0755 "${FAKE_ROOT}/scripts/build-exports.sh"

  DOCS11X_REPO_ROOT="${FAKE_ROOT}" DOCS11X_DOCKER_BIN="${STUB_DOCKER}" FAKE_IMAGE_MISSING=1 \
    CLOUDFLARE_API_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" \
    run bash "${DEPLOY_SH}" --production --build --with-exports --json
  [ "${status}" -eq 0 ]
  [[ "${output}" == *'"dry_run":false'* ]]
  [[ "${output}" == *":/site:ro"* ]]
  [[ "${output}" == *":/app/functions:ro"* ]]
  [ -f "${FAKE_ROOT}/site/_headers" ]
  [ -f "${FAKE_ROOT}/site/_routes.json" ]
}
