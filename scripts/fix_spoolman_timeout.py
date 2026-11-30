#!/usr/bin/env python3
"""Safely enforce a 15-second connect timeout for Moonraker's Spoolman proxy."""
import hashlib
import os
import re
import shutil
import subprocess
import time
import urllib.request
from datetime import datetime

TARGET = "/usr/prog/moonraker/moonraker/moonraker/components/spoolman.py"
LOG = "/tmp/spoolman-timeout-fix.log"
INTERVAL = 15

# Match only the known Spoolman proxy request, not the other Spoolman HTTP calls.
CALL_RE = re.compile(
    r"(?P<head>self\.http_client\.request\(\s*method\s*=\s*method\s*,)"
    r"(?P<middle>.*?)"
    r"(?P<tail>\n(?P<indent>[ \t]*)url\s*=\s*full_url\s*,"
    r"\s*body\s*=\s*body\s*,\s*\))",
    re.DOTALL,
)
TIMEOUT_RE = re.compile(r"connect_timeout\s*=\s*([0-9]+(?:\.[0-9]*)?)\s*,")


def log(message):
    try:
        with open(LOG, "a", encoding="utf-8") as stream:
            stream.write(f"[{datetime.now().astimezone().isoformat(timespec='seconds')}] {message}\n")
    except OSError:
        pass


def moonraker_running():
    try:
        for entry in os.listdir("/proc"):
            if not entry.isdigit():
                continue
            try:
                with open(f"/proc/{entry}/cmdline", "rb") as stream:
                    cmdline = stream.read().replace(b"\0", b" ").lower()
                if b"moonraker" in cmdline and b"spoolman-timeout-fix" not in cmdline:
                    return True
            except (OSError, PermissionError):
                continue
    except OSError:
        pass
    return False


def patch_file():
    try:
        with open(TARGET, "r", encoding="utf-8") as stream:
            original = stream.read()
    except FileNotFoundError:
        return "missing", "Moonraker Spoolman component not found"
    except (OSError, UnicodeError) as exc:
        return "error", f"Cannot read component: {exc}"

    matches = list(CALL_RE.finditer(original))
    if len(matches) != 1:
        return "unknown", f"Expected exactly one Spoolman proxy request; found {len(matches)}. File left unchanged"

    match = matches[0]
    middle = match.group("middle")
    timeout_matches = list(TIMEOUT_RE.finditer(middle))
    if len(timeout_matches) > 1:
        return "unknown", "Multiple connect_timeout values in proxy request. File left unchanged"

    if timeout_matches:
        current = float(timeout_matches[0].group(1))
        if current >= 15.0:
            return "ok", "Spoolman proxy connect_timeout is already 15 seconds"
        new_middle = TIMEOUT_RE.sub("connect_timeout=15.,", middle, count=1)
    else:
        # Insert the setting immediately before url=full_url, preserving indentation.
        indent = match.group("indent")
        if not re.fullmatch(r"\s*", middle):
            return "unknown", "Unexpected arguments in Spoolman proxy request. File left unchanged"
        new_middle = f"\n{indent}connect_timeout=15.,"

    updated = original[:match.start("middle")] + new_middle + original[match.end("middle"):]
    try:
        compile(updated, TARGET, "exec")
    except SyntaxError as exc:
        return "error", f"Patched source failed syntax validation: {exc}. File left unchanged"

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = f"{TARGET}.bak.spoolman-timeout-fix.{stamp}"
    temp = f"{TARGET}.spoolman-timeout-fix.tmp"
    try:
        shutil.copy2(TARGET, backup)
        mode = os.stat(TARGET).st_mode
        with open(temp, "w", encoding="utf-8") as stream:
            stream.write(updated)
        os.chmod(temp, mode)
        os.replace(temp, TARGET)
    except OSError as exc:
        try:
            if os.path.exists(temp):
                os.unlink(temp)
        except OSError:
            pass
        return "error", f"Could not safely write patched component: {exc}"

    return "changed", f"Set Spoolman proxy connect_timeout to 15 seconds; backup: {backup}"


def restart_moonraker():
    url = "http://127.0.0.1:7125/server/restart"
    request = urllib.request.Request(
        url,
        data=b"",
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = response.read().decode("utf-8", errors="replace").strip()
            if response.status == 200:
                log("Moonraker restart requested successfully via API"
                    + (f": {result}" if result else ""))
            else:
                log(f"WARNING: Moonraker API returned HTTP {response.status}")
    except Exception as exc:
        log(f"WARNING: Moonraker API restart failed: {exc}")


def main():
    last_reported = None
    while True:
        status, message = patch_file()
        if status == "changed":
            log(message)
            if moonraker_running():
                # The running process has already imported the old module.
                time.sleep(2)
                restart_moonraker()
        elif status in ("unknown", "error", "missing"):
            try:
                digest = hashlib.sha256(open(TARGET, "rb").read()).hexdigest() if os.path.isfile(TARGET) else status
            except OSError:
                digest = status
            report_key = (status, digest, message)
            if report_key != last_reported:
                log(message)
                last_reported = report_key
        else:
            last_reported = None
        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
