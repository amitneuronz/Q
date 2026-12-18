#!/usr/bin/env bash
set -euo pipefail

# CineEngine 3 (v0.3.1) — macOS workstation bootstrap & preflight script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

DATA_DIR="${CINE_DATA_DIR:-${HOME}/Library/Application Support/CineEngine3}"
TOKEN_FILE="${CINE_TOKEN_FILE:-${DATA_DIR}/api-bearer-token}"
KEYCHAIN_SERVICE="${CINE_KEYCHAIN_SERVICE:-com.cineengine3.local-api}"
KEYCHAIN_ACCOUNT="${CINE_KEYCHAIN_ACCOUNT:-${USER}}"
MIN_FREE_GB="${CINE_MIN_FREE_GB:-200}"
SKIP_KEYCHAIN="${CINE_SKIP_KEYCHAIN:-0}"
STRICT="${CINE_STRICT:-0}"

ERRORS=0
WARNINGS=0

info() { printf "[INFO]  %s\n" "$1"; }
ok()   { printf "[OK]    %s\n" "$1"; }
warn() { printf "[WARN]  %s\n" "$1"; WARNINGS=$((WARNINGS + 1)); }
fail() { printf "[FAIL]  %s\n" "$1"; ERRORS=$((ERRORS + 1)); }

info "CineEngine 3 v0.3.1 macOS bootstrap"
info "Repo root: ${REPO_ROOT}"
info "Data dir:  ${DATA_DIR}"

OS_NAME="$(uname -s)"
ARCH_NAME="$(uname -m)"
if [[ "${OS_NAME}" != "Darwin" ]]; then
  fail "Expected macOS (Darwin), detected ${OS_NAME}."
else
  ok "macOS $(sw_vers -productVersion) (${ARCH_NAME})"
  if [[ "${ARCH_NAME}" != "arm64" ]]; then
    warn "Target workstation is Apple Silicon (arm64); running on ${ARCH_NAME}."
  fi
fi

if command -v sysctl >/dev/null 2>&1; then
  CHIP_BRAND="$(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo "unknown")"
  MEM_BYTES="$(sysctl -n hw.memsize 2>/dev/null || echo 0)"
  MEM_GB="$((MEM_BYTES / 1024 / 1024 / 1024))"
  info "Hardware: ${CHIP_BRAND}, ${MEM_GB} GiB unified memory"
fi

check_cmd() {
  local cmd="$1"
  local label="$2"
  if command -v "${cmd}" >/dev/null 2>&1; then
    ok "${label}: $(command -v "${cmd}")"
    return 0
  else
    fail "${label} (${cmd}) not found on PATH."
    return 1
  fi
}

check_cmd xcode-select "Xcode Command Line Tools" || true
check_cmd python3.12 "Python 3.12" || true
check_cmd node "Node.js" || true
check_cmd git "Git" || true
check_cmd git-lfs "Git LFS" || true
check_cmd caffeinate "caffeinate" || true

if check_cmd ffmpeg "FFmpeg" && check_cmd ffprobe "ffprobe"; then
  FILTERS="$(ffmpeg -hide_banner -filters 2>/dev/null || true)"
  if printf "%s\n" "${FILTERS}" | grep -E '[[:space:]](subtitles|ass)[[:space:]]' >/dev/null; then
    ok "FFmpeg includes libass/subtitles filter (verify HarfBuzz Nastaliq shaping in Spike A7)."
  else
    warn "FFmpeg lacks 'subtitles'/'ass' filter; RTL burn-in requires a HarfBuzz-enabled build."
  fi
fi

if [[ -n "${CINE_UNREAL_EDITOR:-}" ]]; then
  [[ -x "${CINE_UNREAL_EDITOR}" ]] && ok "CINE_UNREAL_EDITOR executable" || warn "CINE_UNREAL_EDITOR not executable"
else
  warn "CINE_UNREAL_EDITOR unset (expected for Track B mock mode; set for Track A spikes)."
fi

mkdir -p \
  "${DATA_DIR}" \
  "${DATA_DIR}/db" \
  "${DATA_DIR}/catalog" \
  "${DATA_DIR}/jobs" \
  "${DATA_DIR}/audio" \
  "${DATA_DIR}/face_bakes" \
  "${DATA_DIR}/artifacts" \
  "${DATA_DIR}/logs"
chmod 700 "${DATA_DIR}"
ok "Initialized runtime directory tree (chmod 700): ${DATA_DIR}"

AVAIL_KB="$(df -Pk "${DATA_DIR}" | awk 'NR==2 {print $4}')"
AVAIL_GB="$((AVAIL_KB / 1024 / 1024))"
if (( AVAIL_GB >= MIN_FREE_GB )); then
  ok "Available SSD headroom: ${AVAIL_GB} GiB (minimum ${MIN_FREE_GB} GiB)"
else
  warn "Available SSD headroom is ${AVAIL_GB} GiB, below ${MIN_FREE_GB} GiB planning baseline."
fi

TOKEN_VALUE=""
if [[ "${SKIP_KEYCHAIN}" != "1" ]] && command -v security >/dev/null 2>&1; then
  TOKEN_VALUE="$(security find-generic-password -s "${KEYCHAIN_SERVICE}" -a "${KEYCHAIN_ACCOUNT}" -w 2>/dev/null || true)"
fi
if [[ -z "${TOKEN_VALUE}" && -f "${TOKEN_FILE}" ]]; then
  TOKEN_VALUE="$(tr -d '\r\n' < "${TOKEN_FILE}")"
fi
if [[ -z "${TOKEN_VALUE}" ]]; then
  TOKEN_VALUE="$(python3.12 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  info "Generated new per-install bearer token."
fi

umask 077
printf "%s\n" "${TOKEN_VALUE}" > "${TOKEN_FILE}"
chmod 600 "${TOKEN_FILE}"
ok "Ensured 0600 headless fallback token file: ${TOKEN_FILE}"

if [[ "${SKIP_KEYCHAIN}" != "1" ]] && command -v security >/dev/null 2>&1; then
  if security add-generic-password -U -s "${KEYCHAIN_SERVICE}" -a "${KEYCHAIN_ACCOUNT}" -w "${TOKEN_VALUE}" >/dev/null 2>&1; then
    ok "Stored bearer token in macOS Keychain (${KEYCHAIN_SERVICE})."
  else
    warn "Could not write to macOS Keychain; launchd workers will use ${TOKEN_FILE} (0600)."
  fi
fi

if [[ -f "${REPO_ROOT}/.env.example" && ! -f "${REPO_ROOT}/.env" ]]; then
  cp "${REPO_ROOT}/.env.example" "${REPO_ROOT}/.env"
  chmod 600 "${REPO_ROOT}/.env"
  ok "Created .env from .env.example (chmod 600)."
fi

info "Summary: ${ERRORS} error(s), ${WARNINGS} warning(s)."
(( ERRORS > 0 )) && exit 1
(( STRICT == 1 && WARNINGS > 0 )) && exit 2
exit 0
