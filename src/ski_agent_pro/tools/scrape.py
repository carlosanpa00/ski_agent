"""Scrape tool — fetch the current snow report for a resort URL."""

import httpx
from bs4 import BeautifulSoup
from typing import Any


async def scrape_snow_report(url: str) -> dict[str, Any]:
    """Fetch and parse the snow report page at *url*.

    Returns a dict with whatever structured fields can be extracted
    (base depth, new snow, conditions text). Missing fields are omitted.
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; ski-agent-pro/0.1; +https://github.com)"
        )
    }
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        try:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            return {"error": str(exc), "url": url}

    soup = BeautifulSoup(resp.text, "html.parser")
    report: dict[str, Any] = {"url": url}

    # Generic heuristics — works on many resort sites.
    for label, selectors in {
        "base_depth": ["[class*='base']", "[class*='snow-depth']"],
        "new_snow": ["[class*='new-snow']", "[class*='overnight']"],
        "conditions": ["[class*='condition']", "[class*='snow-condition']"],
    }.items():
        for sel in selectors:
            el = soup.select_one(sel)
            if el and el.get_text(strip=True):
                report[label] = el.get_text(strip=True)
                break

    return report
