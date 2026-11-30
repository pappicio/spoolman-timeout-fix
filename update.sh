#!/bin/sh
set -eu
PLUGIN_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
chmod 755 "$PLUGIN_DIR/scripts/start.sh" "$PLUGIN_DIR/scripts/fix_spoolman_timeout.py"
exit 0
