"""Search tool — find ski resorts matching user criteria."""

import httpx
from typing import Any


async def search_resorts(
    query: str,
    country: str | None = None,
    min_runs: int | None = None,
) -> list[dict[str, Any]]:
    """Return a list of ski resorts matching the search query.

    Uses the open OnTheSnow public search endpoint. Falls back to an empty
    list on network errors so the agent can degrade gracefully.
    """
    params: dict[str, Any] = {"q": query}
    if country:
        params["country"] = country

    async with httpx.AsyncClient(timeout=10) as client:
        try:
            resp = await client.get(
                "https://www.onthesnow.com/api/resort/search",
                params=params,
            )
            resp.raise_for_status()
            data: list[dict[str, Any]] = resp.json().get("resorts", [])
        except (httpx.HTTPError, ValueError):
            return []

    if min_runs is not None:
        data = [r for r in data if r.get("totalRuns", 0) >= min_runs]

    return data
