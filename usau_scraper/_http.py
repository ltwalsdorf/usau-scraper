"""Shared bounded HTTP transport for the fork; no automatic retries."""
from urllib.parse import urlparse

import requests


class USAUSession(requests.Session):
    """Fail on unavailable pages rather than feeding error HTML into parsers."""

    def request(self, method, url, **kwargs):
        parsed = urlparse(url)
        if (parsed.scheme != "https" or parsed.hostname != "play.usaultimate.org"
                or parsed.port not in (None, 443) or parsed.username or parsed.password):
            raise ValueError("Expected an official USAU HTTPS URL")
        kwargs.setdefault("timeout", (8, 20))
        # A redirect can lead to an unexpected page. Surface it instead of following.
        kwargs["allow_redirects"] = False
        response = super().request(method, url, **kwargs)
        response.raise_for_status()
        if response.status_code != 200:
            raise requests.HTTPError(f"Unexpected HTTP status {response.status_code}",
                                     response=response)
        return response
