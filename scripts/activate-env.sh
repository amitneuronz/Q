# Source this file from the Q repository root: source scripts/activate-env.sh
if [ ! -f .venv/bin/activate ] || [ ! -f pyproject.toml ]; then
    printf '%s\n' 'Run this command from the Q repository root after creating .venv.' >&2
    return 1
fi

. .venv/bin/activate
if [ -f .env ]; then
    case $- in
        *a*) . ./.env ;;
        *) set -a; . ./.env; set +a ;;
    esac
fi

if [ -n "${CINE_FFMPEG:-}" ] && [ -x "${CINE_FFMPEG}" ]; then
    export PATH="$(dirname "${CINE_FFMPEG}"):${PATH}"
elif [ -x /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg ]; then
    export PATH="/opt/homebrew/opt/ffmpeg-full/bin:${PATH}"
fi

if [ -d /Applications/Xcode.app/Contents/Developer ]; then
    export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
fi
