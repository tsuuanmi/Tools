#!/bin/sh
set -eu

usage() {
    cat <<'HELP'
Usage: ./setup.sh [--with-adb] [--with-runtime]

Create .venv and install the Python package. Set TOOLS_PYTHON to choose
the Python version for a new environment (default: 3.12).

Use --with-adb after accepting the Android SDK terms at
https://developer.android.com/tools/releases/platform-tools to also
install Android SDK Platform-Tools inside this checkout.
Use --with-runtime to install the pinned Frida and Textual dependencies.
HELP
}

with_adb=false
with_runtime=false
for option in "$@"; do
    case "$option" in
        --help|-h) usage; exit 0 ;;
        --with-adb) with_adb=true ;;
        --with-runtime) with_runtime=true ;;
        *) usage >&2; exit 2 ;;
    esac
done

case "$(uname -s)" in
    Darwin) platform=darwin ;;
    Linux) platform=linux ;;
    *) printf '%s\n' 'setup.sh supports macOS and Linux.' >&2; exit 1 ;;
esac

project_dir=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd)
cd "$project_dir"
workspace_tools="$project_dir/.tools"
adb_dir="$workspace_tools/platform-tools"
venv_python="$project_dir/.venv/bin/python"

mkdir -p "$workspace_tools"
lock_dir="$workspace_tools/setup.lock"
if ! mkdir "$lock_dir"; then
    printf '%s\n' "Could not acquire the setup lock at $lock_dir." >&2
    exit 1
fi
work_dir=
cleanup() {
    if [ -n "$work_dir" ]; then
        rm -rf -- "$work_dir"
    fi
    rmdir "$lock_dir"
}
trap cleanup 0
trap 'exit 1' HUP INT TERM
work_dir=$(mktemp -d "$workspace_tools/setup.XXXXXX")

download() {
    if ! command -v curl >/dev/null 2>&1; then
        printf '%s\n' 'Install curl to download the requested tools.' >&2
        exit 1
    fi
    curl --fail --silent --show-error --location --retry 2 \
        --proto '=https' --proto-redir '=https' --output "$1" "$2"
}

if [ -x "$workspace_tools/uv/uv" ]; then
    uv="$workspace_tools/uv/uv"
elif command -v uv >/dev/null 2>&1; then
    uv=$(command -v uv)
else
    download "$work_dir/install-uv.sh" 'https://astral.sh/uv/install.sh'
    UV_UNMANAGED_INSTALL="$workspace_tools/uv" sh "$work_dir/install-uv.sh"
    uv="$workspace_tools/uv/uv"
fi

if [ ! -x "$venv_python" ]; then
    if [ -e .venv ] || [ -L .venv ]; then
        printf '%s\n' 'Existing .venv has no executable Python. Move it aside and retry.' >&2
        exit 1
    fi
    "$uv" venv --python "${TOOLS_PYTHON:-3.12}" .venv
fi
"$uv" pip install --python "$venv_python" -e .
if [ "$with_runtime" = true ]; then
    "$uv" pip install --python "$venv_python" 'frida==16.5.9' 'textual==8.2.8'
fi

if [ "$with_adb" = true ]; then
    if [ ! -x "$adb_dir/adb" ]; then
        if [ -e "$adb_dir" ] || [ -L "$adb_dir" ]; then
            printf '%s\n' "Existing $adb_dir has no executable adb. Move it aside and retry." >&2
            exit 1
        fi
        if ! command -v unzip >/dev/null 2>&1; then
            printf '%s\n' 'Install unzip to extract Android SDK Platform-Tools.' >&2
            exit 1
        fi
        download "$work_dir/platform-tools.zip" \
            "https://dl.google.com/android/repository/platform-tools-latest-$platform.zip"
        unzip -q "$work_dir/platform-tools.zip" -d "$work_dir"
        if [ ! -x "$work_dir/platform-tools/adb" ]; then
            printf '%s\n' 'Downloaded Platform-Tools archive has no executable adb.' >&2
            exit 1
        fi
        mv "$work_dir/platform-tools" "$adb_dir"
    fi
    printf '%s\n' 'ADB ready. Run from the repo:' \
        '.venv/bin/python main.py devices --adb .tools/platform-tools/adb'
fi
printf '%s\n' 'Python package ready. Run from the repo:' '.venv/bin/python main.py --help'
