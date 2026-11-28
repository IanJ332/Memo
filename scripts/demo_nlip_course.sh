#!/bin/sh
# SPDX-License-Identifier: MIT
# Offline, Intel macOS/Python 3.12; no acquisition, model, ledger, or container.
set -eu
cd "$(dirname "$0")/.."
umask 077
if [ "$(uname -s)" != Darwin ] || [ "$(uname -m)" != x86_64 ]; then
  echo 'PLATFORM_NOT_QUALIFIED: this lock is for Intel macOS; Linux qualification is pending.' >&2
  exit 2
fi
command -v sandbox-exec >/dev/null 2>&1 || { echo 'SANDBOX_EXEC_REQUIRED' >&2; exit 2; }
if [ -L .venv ]; then
  echo 'SYMLINK_VENV_FORBIDDEN: existing link preserved.' >&2
  exit 2
fi
created=0
setup_log=
cleanup() {
  result=$?
  trap - EXIT HUP INT TERM
  if [ -n "$setup_log" ]; then rm -f "$setup_log"; fi
  if [ "$created" = 1 ] && [ "$result" != 0 ]; then rm -rf .venv; fi
  exit "$result"
}
trap cleanup EXIT
trap 'exit 130' HUP INT TERM
offline() {
  env -i PATH=/usr/bin:/bin sandbox-exec -p '(version 1)(allow default)(deny network*)' "$@"
}
if [ ! -e .venv ]; then
  if [ -z "${MEMLIFE_BOOTSTRAP_PYTHON:-}" ] || [ -z "${MEMLIFE_WHEELHOUSE:-}" ]; then
    echo 'BOOTSTRAP_SETTINGS_REQUIRED: set MEMLIFE_BOOTSTRAP_PYTHON and MEMLIFE_WHEELHOUSE.' >&2
    exit 2
  fi
  offline "$MEMLIFE_BOOTSTRAP_PYTHON" -I -B scripts/course_demo.py --check-wheelhouse "$MEMLIFE_WHEELHOUSE"
  setup_log=$(mktemp)
  created=1
  if ! offline "$MEMLIFE_BOOTSTRAP_PYTHON" -I -B -m venv --without-pip .venv >"$setup_log" 2>&1; then
    echo 'VENV_CREATION_FAILED' >&2; exit 2
  fi
  if ! offline "$MEMLIFE_BOOTSTRAP_PYTHON" -I -B -m pip --python .venv/bin/python install \
      --isolated --disable-pip-version-check --no-index --no-cache-dir --no-deps \
      --only-binary=:all: --require-hashes --find-links "$MEMLIFE_WHEELHOUSE" \
      -r requirements/nlip-minimum-macos-py312.lock >"$setup_log" 2>&1; then
    echo 'OFFLINE_INSTALLATION_FAILED' >&2; exit 2
  fi
fi
[ -x .venv/bin/python ] || { echo 'EXISTING_VENV_INVALID: preserved; use a fresh checkout.' >&2; exit 2; }
offline .venv/bin/python -I -B scripts/course_demo.py --check-environment
if ! offline .venv/bin/python -I -B -m pip --disable-pip-version-check check >/dev/null 2>&1; then
  echo 'DEPENDENCY_CHECK_FAILED' >&2; exit 2
fi
env -i PATH=/usr/bin:/bin sandbox-exec -f scripts/nlip_loopback.sb \
    .venv/bin/python -I -B scripts/course_demo.py
