from __future__ import annotations

from collections.abc import Mapping

import requests

from watchdog_engine.config import DEFAULT_HEADERS
from watchdog_engine.models import TargetConfig


def fetch_html(target: TargetConfig) -> str:
    if target.fetch_mode == "static":
        return _fetch_static(target)
    if target.fetch_mode == "browser":
        return _fetch_browser(target)
    raise ValueError(f"Unsupported fetch_mode '{target.fetch_mode}' for {target.id}")


def _merged_headers(extra_headers: Mapping[str, str]) -> dict[str, str]:
    merged = dict(DEFAULT_HEADERS)
    merged.update(extra_headers)
    return merged


def _fetch_static(target: TargetConfig) -> str:
    response = requests.get(
        target.url,
        headers=_merged_headers(target.headers),
        timeout=target.timeout_seconds,
    )
    response.raise_for_status()

    if not response.encoding:
        response.encoding = response.apparent_encoding

    return response.text


def _fetch_browser(target: TargetConfig) -> str:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Browser mode requires Playwright. Install it with "
            "'pip install playwright' and 'playwright install chromium'."
        ) from exc

    headers = _merged_headers(target.headers)
    user_agent = headers.pop("User-Agent")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(user_agent=user_agent, extra_http_headers=headers)
        page.goto(
            target.url,
            wait_until="networkidle",
            timeout=target.timeout_seconds * 1000,
        )
        if target.wait_for_selector:
            page.wait_for_selector(target.wait_for_selector, timeout=target.timeout_seconds * 1000)
        if target.extra_wait_ms:
            page.wait_for_timeout(target.extra_wait_ms)
        html = page.content()
        browser.close()

    return html

