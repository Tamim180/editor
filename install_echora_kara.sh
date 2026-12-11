#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$ROOT/.tools/echora-kara"
PYTHON="$ROOT/.venv-echora/bin/python"
MODEL_DIR="$ROOT/models/echora-kara-300m"

if ! command -v uv >/dev/null 2>&1; then
    echo "uv is required. Install it with: pip install uv" >&2
    exit 1
fi
if ! command -v espeak-ng >/dev/null 2>&1; then
    echo "espeak-ng is required. On Arch Linux: sudo pacman -S espeak-ng" >&2
    exit 1
fi

mkdir -p "$ROOT/.tools" "$ROOT/models"
if [ ! -d "$REPO/.git" ]; then
    git clone --depth 1 https://github.com/hcx-labs/echora-kara.git "$REPO"
fi

if [ ! -x "$PYTHON" ]; then
    uv venv --python 3.12 "$ROOT/.venv-echora"
fi

uv pip install --python "$PYTHON" \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -e "$REPO"

PATH="$ROOT/.venv-echora/bin:$PATH" sh "$REPO/scripts/fetch_resources.sh"
"$ROOT/.venv-echora/bin/hf" download hcxlabs/echora-kara-300m --local-dir "$MODEL_DIR"

echo "Echora Kara is installed. Start LRCVID normally; Bengali lyric alignment will use it automatically."
