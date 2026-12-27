"""Shared bounded HTTP transport for the fork; no automatic retries."""
from contextlib import contextmanager
from contextvars import ContextVar
from urllib.parse import urlparse

import requests

_allow_url = ContextVar("usau_allow_url", default=None)


@contextmanager
def permitted_urls(predicate):
    """Scope an optional URL policy to a validation run, including nested sessions."""
    token = _allow_url.set(predicate)
    try:
        yield
    finally:
        _allow_url.reset(token)


class USAUSession(requests.Session):
    """Fail on unavailable pages rather than feeding error HTML into parsers."""

    def request(self, method, url, **kwargs):
        parsed = urlparse(url)
        if (parsed.scheme != "https" or parsed.hostname != "play.usaultimate.org"
                or parsed.port not in (None, 443) or parsed.username or parsed.password):
            raise ValueError("Expected an official USAU HTTPS URL")
        predicate = _allow_url.get()
        if predicate is not None and not predicate(url):
            raise PermissionError("USAU robots policy does not permit this retrieval")
        kwargs.setdefault("timeout", (8, 20))
        # A redirect can lead to an unexpected page. Surface it instead of following.
        kwargs["allow_redirects"] = False
        response = super().request(method, url, **kwargs)
        response.raise_for_status()
        if response.status_code != 200:
            raise requests.HTTPError(f"Unexpected HTTP status {response.status_code}",
                                     response=response)
        return response
