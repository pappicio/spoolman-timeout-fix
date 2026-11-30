#!/bin/sh
PYTHON=/usr/data/python-hf/bin/python3
SCRIPT=/usr/data/opencreator/plugins/spoolman-timeout-fix/scripts/fix_spoolman_timeout.py

if [ ! -x "$PYTHON" ]; then
    PYTHON=python3
fi

exec "$PYTHON" "$SCRIPT"
