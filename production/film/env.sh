# Source this file in production/film. Existing overrides take precedence.
export PY="${PY:-python3}"
export FF="${FF:-ffmpeg}"
if [ -z "${B:-}" ]; then
    B=blender
    if ! command -v blender >/dev/null && [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
        B=/Applications/Blender.app/Contents/MacOS/Blender
    fi
fi
export B PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
