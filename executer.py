"""Chatbot interactivo de planificación de esquí con modelo local (Ollama)."""

import asyncio
import json
from datetime import date

from ollama import chat
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from ski_agent_pro.tools.plan import build_itinerary
from ski_agent_pro.tools.search import search_resorts
from ski_agent_pro.prompts.system import SYSTEM_PROMPT

console = Console()
MODEL = "gemma4:latest"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_resorts",
            "description": "Busca estaciones de esquí por nombre o país",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Nombre o término de búsqueda"},
                    "country": {"type": "string", "description": "País (opcional)"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build_itinerary",
            "description": "Construye un itinerario día a día para un viaje de esquí",
            "parameters": {
                "type": "object",
                "properties": {
                    "resort_name": {"type": "string"},
                    "arrival": {"type": "string", "description": "Fecha de llegada en formato YYYY-MM-DD"},
                    "nights": {"type": "integer", "description": "Número de noches"},
                    "skill_level": {
                        "type": "string",
                        "enum": ["beginner", "intermediate", "advanced", "expert"],
                    },
                    "interests": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Intereses: apres-ski, spa, snowboard",
                    },
                },
                "required": ["resort_name", "arrival", "nights"],
            },
        },
    },
]


def call_tool(name: str, args: dict) -> str:
    if name == "search_resorts":
        results = asyncio.run(search_resorts(**args))
        if not results:
            return "No se encontraron estaciones con esos criterios."
        return json.dumps(results[:5], ensure_ascii=False, indent=2)

    if name == "build_itinerary":
        if isinstance(args.get("arrival"), str):
            args["arrival"] = date.fromisoformat(args["arrival"])
        plan = build_itinerary(**args)
        return json.dumps(plan, ensure_ascii=False, indent=2, default=str)

    return f"Herramienta desconocida: {name}"


def run_chatbot() -> None:
    console.print(
        Panel(
            "[bold cyan]SkiPro[/bold cyan] — Asistente de viajes de esquí\n"
            f"[dim]Modelo: {MODEL}[/dim]",
            expand=False,
        )
    )
    console.print("Cuéntame a qué país o estación quieres ir. Escribe [bold]salir[/bold] para terminar.\n")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = Prompt.ask("[bold green]Tú[/bold green]")
        except (KeyboardInterrupt, EOFError):
            break

        if user_input.strip().lower() in ("salir", "exit", "quit", "q"):
            console.print("[dim]¡Hasta la próxima! Que disfrutes las pistas.[/dim]")
            break

        if not user_input.strip():
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            response = chat(model=MODEL, messages=messages, tools=TOOLS)
        except Exception as exc:
            console.print(f"[red]Error al conectar con Ollama:[/red] {exc}")
            console.print(f"[dim]¿Está Ollama corriendo? Prueba: ollama run {MODEL}[/dim]")
            messages.pop()  # descarta el mensaje que falló
            continue

        msg = response.message

        # Bucle de herramientas
        while msg.tool_calls:
            for tc in msg.tool_calls:
                console.print(f"[dim]→ usando herramienta: {tc.function.name}[/dim]")
                result = call_tool(tc.function.name, tc.function.arguments)
                messages.append(msg)
                messages.append({
                    "role": "tool",
                    "content": result,
                    "name": tc.function.name,
                })

            response = chat(model=MODEL, messages=messages, tools=TOOLS)
            msg = response.message

        reply = msg.content or ""
        messages.append({"role": "assistant", "content": reply})

        console.print(f"\n[bold blue]SkiPro[/bold blue]")
        console.print(Markdown(reply))
        console.print()


if __name__ == "__main__":
    run_chatbot()
