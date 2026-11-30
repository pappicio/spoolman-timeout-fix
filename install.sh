#!/bin/sh
set -eu

PLUGIN_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
MOONRAKER_ROOT="/usr/prog/moonraker/moonraker"
COMPONENTS="$MOONRAKER_ROOT/moonraker/components"
MODULE="$PLUGIN_DIR/scripts/spoolman_runtime_patch.py"
LINK="$COMPONENTS/spoolman_runtime_patch.py"
CONFIG="/usr/data/opencreator/klipper/config/moonraker.conf"
PYTHON="/usr/prog/moonraker/moonraker-env/bin/python"

[ -f "$MODULE" ] || {
    echo "[Spoolman Timeout Fix] ERROR: Runtime module missing"
    exit 1
}

[ -x "$PYTHON" ] || {
    echo "[Spoolman Timeout Fix] ERROR: Moonraker Python not found"
    exit 1
}

[ -f "$CONFIG" ] || {
    echo "[Spoolman Timeout Fix] ERROR: Moonraker config not found"
    exit 1
}

"$PYTHON" -m py_compile "$MODULE"

PYTHONPATH="$MOONRAKER_ROOT" "$PYTHON" -c \
    "import moonraker.components.spoolman_runtime_patch"

if [ -e "$LINK" ] || [ -L "$LINK" ]; then
    [ -L "$LINK" ] && [ "$(readlink "$LINK")" = "$MODULE" ] || {
        echo "[Spoolman Timeout Fix] ERROR: Component path already occupied"
        exit 1
    }
else
    ln -s "$MODULE" "$LINK"
fi

"$PYTHON" - "$CONFIG" <<'PY'
import os
import sys
import tempfile

path = sys.argv[1]
with open(path, encoding="utf-8") as f:
    content = f.read()

section = "[spoolman_runtime_patch]"
if section not in content.splitlines():
    fd, temp = tempfile.mkstemp(dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content.rstrip() + "\n\n" + section + "\n")
        os.chmod(temp, os.stat(path).st_mode)
        os.replace(temp, path)
    except Exception:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise
PY

chmod 755 "$PLUGIN_DIR/install.sh" "$PLUGIN_DIR/uninstall.sh" "$PLUGIN_DIR/update.sh"

echo "[Spoolman Timeout Fix] Installation completed."

if command -v curl >/dev/null 2>&1; then
    curl -sS -X POST http://127.0.0.1:7125/server/restart || true
fi

exit 0
