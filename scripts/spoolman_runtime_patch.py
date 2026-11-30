import contextvars

from moonraker.components.http_client import HttpClient
from moonraker.components.spoolman import SpoolManager


_spoolman_request = contextvars.ContextVar(
    "spoolman_proxy_request", default=False
)

_original_proxy = SpoolManager._proxy_spoolman_request
_original_request = HttpClient.request


async def _patched_proxy(self, web_request):
    token = _spoolman_request.set(True)
    try:
        return await _original_proxy(self, web_request)
    finally:
        _spoolman_request.reset(token)


async def _patched_request(self, *args, **kwargs):
    if _spoolman_request.get():
        kwargs["connect_timeout"] = max(
            float(kwargs.get("connect_timeout", 5.0)), 15.0
        )
    return await _original_request(self, *args, **kwargs)


if not getattr(SpoolManager._proxy_spoolman_request,
               "_spoolman_runtime_patch", False):
    _patched_proxy._spoolman_runtime_patch = True
    SpoolManager._proxy_spoolman_request = _patched_proxy

if not getattr(HttpClient.request, "_spoolman_runtime_patch", False):
    _patched_request._spoolman_runtime_patch = True
    HttpClient.request = _patched_request


class SpoolmanRuntimePatch:
    async def initialize(self):
        pass


def load_component(config):
    return SpoolmanRuntimePatch()
