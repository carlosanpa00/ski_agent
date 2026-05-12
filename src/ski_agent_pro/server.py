"""MCP server entry point for ski_agent_pro."""

import asyncio
from datetime import date
from typing import Any

from fastmcp import FastMCP
from rich.console import Console

from .tools.search import search_resorts
from .tools.scrape import scrape_snow_report
from .tools.plan import build_itinerary
from .prompts.system import SYSTEM_PROMPT

console = Console()
mcp = FastMCP("SkiAgentPro", instructions=SYSTEM_PROMPT)


@mcp.tool()
async def search(
    query: str,
    country: str | None = None,
    min_runs: int | None = None,
) -> list[dict[str, Any]]:
    """Search for ski resorts matching a query."""
    results = await search_resorts(query, country=country, min_runs=min_runs)
    console.print(f"[cyan]search[/cyan] '{query}' → {len(results)} result(s)")
    return results


@mcp.tool()
async def snow_report(url: str) -> dict[str, Any]:
    """Fetch the current snow report from a resort page URL."""
    report = await scrape_snow_report(url)
    console.print(f"[cyan]snow_report[/cyan] {url}")
    return report


@mcp.tool()
def itinerary(
    resort_name: str,
    arrival: str,
    nights: int,
    skill_level: str = "intermediate",
    interests: list[str] | None = None,
) -> dict[str, Any]:
    """Build a personalised ski trip itinerary.

    *arrival* must be an ISO date string (YYYY-MM-DD).
    *skill_level* is one of: beginner, intermediate, advanced, expert.
    *interests* may include: apres-ski, spa, snowboard.
    """
    arrival_date = date.fromisoformat(arrival)
    plan = build_itinerary(
        resort_name,
        arrival=arrival_date,
        nights=nights,
        skill_level=skill_level,
        interests=interests,
    )
    console.print(f"[cyan]itinerary[/cyan] {resort_name} × {nights} nights")
    return plan


@mcp.resource("ski://system-prompt")
def get_system_prompt() -> str:
    """Expose the agent system prompt as an MCP resource."""
    return SYSTEM_PROMPT


def main() -> None:
    console.print("[bold green]SkiAgentPro MCP server starting…[/bold green]")
    mcp.run()


if __name__ == "__main__":
    main()
