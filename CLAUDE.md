# ski_agent_pro

An intelligent agent for planning ski trips.

## Purpose

`ski_agent_pro` is an AI-powered assistant that helps users plan ski vacations end-to-end. It can research resorts, check snow conditions, compare lift pass prices, suggest optimal travel dates, and build personalized itineraries.

## Stack

| Library | Role |
|---|---|
| `fastmcp` | MCP server layer — exposes agent tools and resources |
| `httpx` | Async HTTP client for fetching resort data and APIs |
| `beautifulsoup4` | HTML parsing for scraping snow reports and resort pages |
| `rich` | Terminal output formatting and progress display |

## Project layout

```
ski_agent_pro/
├── .venv/               # Virtual environment (not committed)
├── src/
│   └── ski_agent_pro/
│       ├── __init__.py
│       ├── server.py    # MCP server entry point
│       ├── tools/       # Agent tools (search, scrape, plan)
│       └── prompts/     # System and user prompt templates
├── tests/
├── CLAUDE.md
└── pyproject.toml
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install fastmcp httpx rich beautifulsoup4
```

## Running the agent

```bash
python -m ski_agent_pro.server
```
