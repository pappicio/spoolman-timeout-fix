# Spoolman Timeout Fix

OpenCreator plugin for Creator 5. At every printer boot, it checks the exact Moonraker Spoolman proxy request and enforces a minimum TCP connect timeout of 15 seconds.

## Behavior
- Runs once during startup and exits immediately after the check.
- Does not run a background watcher, polling loop, or resident Python process.
- Changes only the recognized `server.spoolman.proxy` HTTP request.
- Raises values below 15 seconds to 15; preserves values of 15 seconds or higher.
- Creates a timestamped backup beside `spoolman.py` before every modification.
- Validates Python syntax before replacing the source file.
- If it changes the source while Moonraker is running, it requests `POST http://127.0.0.1:7125/server/restart`.
- If the source layout is unexpected, it leaves the file untouched and logs the issue.

Runtime log: `/tmp/spoolman-timeout-fix.log`

Target: `/usr/prog/moonraker/moonraker/moonraker/components/spoolman.py`

Removing the plugin does not revert the source patch, to avoid overwriting changes made by a later Moonraker update.
