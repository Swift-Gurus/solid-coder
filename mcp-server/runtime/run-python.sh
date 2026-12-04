#!/bin/sh
# Runs a plugin Python script on a plugin-owned virtualenv so the host's PATH
# or repository-selected python3.12 cannot change which dependencies load.
#
# Usage: sh run-python.sh <script> [args...]
#
# stdout and stdin belong to the launched script (MCP stdio, hook JSON), so all
# provisioning output goes to stderr and installers never read stdin.
set -eu

if [ "$#" -lt 1 ]; then
    echo "usage: run-python.sh <script> [args...]" >&2
    exit 64
fi

script=$1
shift

launcher_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
plugin_root=$(CDPATH= cd -- "$launcher_dir/../.." && pwd -P)
case $script in
    /*) ;;
    *) script=$plugin_root/$script ;;
esac

requirements=$plugin_root/requirements-runtime.txt
runtime_home=${SOLID_CODER_RUNTIME_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/solid-coder/runtime}
lock_wait_seconds=600

hash_requirements() {
    if command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$requirements"
    else
        sha256sum "$requirements"
    fi
}

key=$(hash_requirements | cut -c1-16)
venv=$runtime_home/venvs/$key
marker=$venv/.solid-coder-ready
lock=$venv.lock
owns_lock=0

is_ready() {
    [ -f "$marker" ] && [ -x "$venv/bin/python" ]
}

release_lock() {
    if [ "$owns_lock" = 1 ]; then
        owns_lock=0
        rm -rf "$lock"
    fi
}

# Moves a lock whose recorded holder is dead out of the way.
recover_stale_lock() {
    dead_pid=$1
    stale=$lock.stale.$$
    if mv "$lock" "$stale" 2>/dev/null; then
        if [ "$(cat "$stale/pid" 2>/dev/null || true)" = "$dead_pid" ]; then
            rm -rf "$stale"
        else
            mv "$stale" "$lock" 2>/dev/null || rm -rf "$stale"
        fi
    fi
}

acquire_lock() {
    waited=0
    while ! mkdir "$lock" 2>/dev/null; do
        holder=$(cat "$lock/pid" 2>/dev/null || true)
        if [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null; then
            recover_stale_lock "$holder"
            continue
        fi
        if [ "$waited" -ge $((lock_wait_seconds * 5)) ]; then
            echo "solid-coder: timed out waiting for runtime lock $lock" >&2
            exit 1
        fi
        sleep 0.2
        waited=$((waited + 1))
    done
    owns_lock=1
    echo "$$" >"$lock/pid"
}

install_with_uv() {
    env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT -u UV_PYTHON UV_NO_CONFIG=1 \
        uv venv --python 3.12 "$venv" &&
        env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT -u UV_PYTHON UV_NO_CONFIG=1 \
            uv pip install --python "$venv/bin/python" -r "$requirements"
}

install_with_pip() {
    python3.12 -I -m venv "$venv" &&
        "$venv/bin/python" -I -m pip install --disable-pip-version-check -r "$requirements"
}

provision() {
    if command -v uv >/dev/null 2>&1; then
        install_with_uv
    elif command -v python3.12 >/dev/null 2>&1; then
        install_with_pip
    else
        echo "solid-coder: needs uv or python3.12 on PATH to create its runtime" >&2
        return 2
    fi
}

if ! is_ready; then
    mkdir -p "$runtime_home/venvs"
    trap release_lock EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    acquire_lock
    if ! is_ready; then
        rm -rf "$venv"
        status=0
        provision >&2 </dev/null || status=$?
        if [ "$status" -ne 0 ]; then
            rm -rf "$venv"
            if [ "$status" -ne 2 ]; then
                echo "solid-coder: failed to install runtime from $requirements" >&2
            fi
            exit 1
        fi
        : >"$marker"
    fi
    release_lock
    trap - EXIT INT TERM
fi

exec "$venv/bin/python" -E -s "$script" "$@"
