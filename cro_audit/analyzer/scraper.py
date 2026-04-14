import time
from dataclasses import dataclass, field
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from config import REQUEST_TIMEOUT, USER_AGENT


@dataclass
class PageData:
    url: str
    final_url: str = ""
    status_code: int = 0
    html: str = ""
    soup: BeautifulSoup = None
    load_time_ms: float = 0.0
    content_length: int = 0
    response_headers: dict = field(default_factory=dict)
    error: str = None


def fetch_page(url: str) -> PageData:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return PageData(url=url, error="URL must start with http:// or https://")
    if not parsed.netloc:
        return PageData(url=url, error="Invalid URL — please include a domain name")

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    try:
        start = time.perf_counter()
        response = requests.get(
            url,
            headers=headers,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True,
        )
        load_time_ms = (time.perf_counter() - start) * 1000

        if response.status_code == 403:
            return PageData(
                url=url,
                error="Page blocked automated access (HTTP 403). Try a different URL or check if the page requires login.",
            )
        if response.status_code == 404:
            return PageData(url=url, error="Page not found (HTTP 404). Check the URL and try again.")
        if response.status_code >= 400:
            return PageData(
                url=url,
                error=f"Page returned an error (HTTP {response.status_code}). The URL may be unavailable.",
            )

        soup = BeautifulSoup(response.text, "lxml")
        return PageData(
            url=url,
            final_url=response.url,
            status_code=response.status_code,
            html=response.text,
            soup=soup,
            load_time_ms=round(load_time_ms, 1),
            content_length=len(response.text),
            response_headers=dict(response.headers),
        )

    except requests.exceptions.Timeout:
        return PageData(
            url=url,
            error=f"Page took too long to respond (>{REQUEST_TIMEOUT}s). Try again or check if the site is online.",
        )
    except requests.exceptions.SSLError:
        return PageData(url=url, error="SSL certificate error. The page may have a security configuration issue.")
    except requests.exceptions.ConnectionError:
        return PageData(
            url=url,
            error="Could not connect to the URL. Check if the address is correct and the site is online.",
        )
    except Exception as exc:
        return PageData(url=url, error=f"Unexpected error fetching page: {type(exc).__name__}")
