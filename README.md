# ski_agent_pro

Agente inteligente para planificar viajes de esquí, construido sobre el protocolo **MCP (Model Context Protocol)**.

---

## Cómo se conecta el agente con MCP

El agente expone su funcionalidad mediante un servidor MCP implementado con **FastMCP**. Un LLM (u otro cliente MCP) se conecta al servidor y puede invocar tools y leer resources directamente, sin llamar al código Python de forma directa.

```
┌─────────────────────────────────────────────┐
│           Cliente MCP  (LLM / IDE)          │
│                                             │
│  llama tools:          lee resources:       │
│  · search              · ski://system-prompt│
│  · snow_report                              │
│  · itinerary                                │
└──────────────┬──────────────────────────────┘
               │  MCP protocol (stdio / SSE)
               ▼
┌─────────────────────────────────────────────┐
│         server.py  —  FastMCP server        │
│         nombre: "SkiAgentPro"               │
│                                             │
│  @mcp.tool()        @mcp.resource()         │
│  search()           get_system_prompt()     │
│  snow_report()      uri: ski://system-prompt│
│  itinerary()                                │
└──────┬───────────────────────────────┬──────┘
       │ delega en                     │ lee de
       ▼                               ▼
┌──────────────────────┐   ┌───────────────────────┐
│   tools/             │   │   prompts/system.py   │
│   search.py          │   │   SYSTEM_PROMPT       │
│   scrape.py          │   │   (str constante)     │
│   plan.py            │   └───────────────────────┘
└──────────────────────┘
```

### ¿Qué registra cada decorador?

| Decorador | Nombre MCP | Qué puede hacer el cliente |
|---|---|---|
| `@mcp.tool()` | `search` | Buscar resorts por nombre, país o número de pistas |
| `@mcp.tool()` | `snow_report` | Obtener el parte de nieve actual de una URL de resort |
| `@mcp.tool()` | `itinerary` | Generar un itinerario personalizado día a día |
| `@mcp.resource()` | `ski://system-prompt` | Leer el prompt del sistema del agente |

---

## Flujo de cada tool MCP

### `search`
```
Cliente MCP  →  search(query, country?, min_runs?)
                  └─  search_resorts()  [tools/search.py]
                        └─  httpx GET → onthesnow.com/api/resort/search
                              └─  filtra por totalRuns si min_runs fue dado
                                    └─  retorna  list[dict]  al cliente
```

### `snow_report`
```
Cliente MCP  →  snow_report(url)
                  └─  scrape_snow_report()  [tools/scrape.py]
                        └─  httpx GET  →  URL arbitraria del resort
                              └─  BeautifulSoup  →  heurísticas CSS
                                    extrae: base_depth, new_snow, conditions
                                    └─  retorna  dict  al cliente
```

### `itinerary`
```
Cliente MCP  →  itinerary(resort, arrival, nights, skill_level?, interests?)
                  └─  build_itinerary()  [tools/plan.py]
                        ├─ día 0     → actividades de llegada fijas
                        ├─ días 1…N-1→ _daily_activities(skill_level, interests)
                        │               ├─ base según nivel: beginner / intermediate
                        │               │                    advanced / expert
                        │               └─ extras: apres-ski, spa, snowboard
                        └─ día N     → actividades de salida fijas
                              └─  retorna  dict  con campo "days" al cliente
```

---

## Arquitectura de módulos

```
ski_agent_pro/
├── server.py              ← Punto de entrada MCP; registra tools y resources
│
├── tools/
│   ├── search.py          ← HTTP hacia onthesnow API; filtrado por pistas
│   ├── scrape.py          ← HTTP + BeautifulSoup; heurísticas CSS genéricas
│   └── plan.py            ← Lógica pura; genera itinerario sin I/O externa
│
└── prompts/
    └── system.py          ← SYSTEM_PROMPT; inyectado en FastMCP e
                             expuesto como resource ski://system-prompt
```

| Módulo | Dependencias externas |
|---|---|
| `server.py` | `fastmcp`, `rich` |
| `tools/search.py` | `httpx` |
| `tools/scrape.py` | `httpx`, `beautifulsoup4` |
| `tools/plan.py` | ninguna |
| `prompts/system.py` | ninguna |

---

## Setup y ejecución

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install fastmcp httpx rich beautifulsoup4

# Iniciar el servidor MCP
python -m ski_agent_pro.server
# o con el script CLI
ski-agent
```

El servidor queda escuchando en stdio (por defecto en FastMCP), listo para ser consumido por cualquier cliente MCP compatible.
