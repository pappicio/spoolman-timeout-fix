# Spoolman Timeout Fix

OpenCreator plugin for Creator 5. It keeps the Moonraker Spoolman proxy request at a 15-second TCP connect timeout.

## Behavior

- Runs as a background startup service.
- Checks the installed `spoolman.py` every 15 seconds.
- Changes only the recognized `server.spoolman.proxy` HTTP request.
- Does nothing when the timeout is already 15 seconds.
- Creates a timestamped backup beside `spoolman.py` before every modification.
- Validates Python syntax before replacing the source file.
- If a Moonraker update restores the old code, it patches it again. If Moonraker is already running, it requests `POST http://127.0.0.1:7125/server/restart` so the corrected module is loaded.
- If the source layout is unexpected, it leaves the file untouched and logs the issue.

Runtime log: `/tmp/spoolman-timeout-fix.log`

Target: `/usr/prog/moonraker/moonraker/moonraker/components/spoolman.py`

## Install

Install the ZIP with OpenCreator Plugin Manager / `oc-plugin install`.

## Notes

The plugin does not change `[spoolman]` in `moonraker.conf`; it enforces the timeout in the exact Moonraker proxy call. Removing the plugin does not revert the source patch, to avoid overwriting changes made by a later Moonraker update.
