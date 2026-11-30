# Spoolman Timeout Fix

OpenCreator plugin for Creator 5. Raises the connect timeout of Moonraker's Spoolman proxy (`/server/spoolman/proxy`) from 5s to 15s.

## How it works
- Uses the native OpenCreator mechanism: `moonraker_components` + `moonraker_config` in the manifest. No install/uninstall scripts, no symlinks or config edits done by hand.
- The component wraps `HttpClient.request` in memory and only touches calls made by `SpoolManager._proxy_spoolman_request`. Values already >= 15s are kept.
- Nothing on disk in Moonraker is modified: removing the plugin fully reverts the behavior.

Check it is active: `grep spoolman_runtime_patch /usr/data/logs/moonraker.log` (line "active (min connect_timeout 15.0s)").
