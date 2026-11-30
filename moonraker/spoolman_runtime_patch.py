"""Moonraker component: raise the connect timeout of the Spoolman proxy.

Moonraker's /server/spoolman/proxy uses http_client.request() with the
default connect_timeout (5s). This wraps HttpClient.request and raises it to
at least MIN_CONNECT_TIMEOUT, but only for calls coming from
SpoolManager._proxy_spoolman_request.

The caller is detected from the stack, not by patching SpoolManager: the
endpoint is registered as a bound method in SpoolManager.__init__, so a
class-level patch done after [spoolman] is loaded would have no effect.
"""
import logging
import sys

from moonraker.components.http_client import HttpClient

MIN_CONNECT_TIMEOUT = 15.0
PROXY_FUNC = "_proxy_spoolman_request"

_original_request = HttpClient.request


async def _patched_request(self, *args, **kwargs):
    try:
        caller = sys._getframe(1).f_code
        if caller.co_name == PROXY_FUNC and \
                caller.co_filename.endswith("spoolman.py"):
            kwargs["connect_timeout"] = max(
                float(kwargs.get("connect_timeout", 5.0)),
                MIN_CONNECT_TIMEOUT
            )
    except Exception:
        logging.exception("spoolman_runtime_patch: caller check failed")
    return await _original_request(self, *args, **kwargs)


if not getattr(HttpClient.request, "_spoolman_runtime_patch", False):
    _patched_request._spoolman_runtime_patch = True
    HttpClient.request = _patched_request
    logging.info("spoolman_runtime_patch: active "
                 f"(min connect_timeout {MIN_CONNECT_TIMEOUT}s)")


class SpoolmanRuntimePatch:
    pass


def load_component(config):
    return SpoolmanRuntimePatch()
