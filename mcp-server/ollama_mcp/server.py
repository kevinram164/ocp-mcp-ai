"""
MCP server exposing Ollama as tools for Cursor / MCP hosts.

Run locally (stdio — used by Cursor):
    python ollama_mcp/server.py

Environment variables:
    OLLAMA_HOST   — Ollama API base URL (default: http://127.0.0.1:11434)
    OLLAMA_MODEL  — Default model name (default: qwen2.5:7b)
"""

from __future__ import annotations

import json
import os

import httpx
from mcp.server.fastmcp import FastMCP

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

mcp = FastMCP(
    "ollama",
    instructions=(
        "Tools for interacting with a local Ollama LLM server. "
        "Use list_ollama_models to see available models, "
        "then chat_with_ollama to send prompts."
    ),
)


def _ollama_client() -> httpx.Client:
    return httpx.Client(base_url=OLLAMA_HOST, timeout=httpx.Timeout(300.0, connect=10.0))


@mcp.tool()
def list_ollama_models() -> str:
    """List all models currently available on the Ollama server."""
    with _ollama_client() as client:
        response = client.get("/api/tags")
        response.raise_for_status()
        data = response.json()

    models = data.get("models", [])
    if not models:
        return f"No models found on Ollama at {OLLAMA_HOST}. Run: ollama pull {DEFAULT_MODEL}"

    lines = [f"Ollama server: {OLLAMA_HOST}", f"Models ({len(models)}):"]
    for m in models:
        name = m.get("name", "unknown")
        size_gb = m.get("size", 0) / (1024**3)
        lines.append(f"  - {name} ({size_gb:.1f} GB)")
    return "\n".join(lines)


@mcp.tool()
def chat_with_ollama(prompt: str, model: str = DEFAULT_MODEL) -> str:
    """
    Send a prompt to Ollama and return the model's text response.

    Args:
        prompt: The user message / question to send.
        model: Ollama model name (e.g. qwen2.5:7b, llama3.2:3b).
    """
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
    }
    with _ollama_client() as client:
        response = client.post("/api/chat", json=payload)
        response.raise_for_status()
        data = response.json()

    message = data.get("message", {})
    content = message.get("content", "")
    if not content:
        return f"Empty response from model '{model}'. Raw: {json.dumps(data)[:500]}"
    return content


@mcp.tool()
def get_ollama_model_info(model: str = DEFAULT_MODEL) -> str:
    """
    Get detailed information about a specific Ollama model.

    Args:
        model: Ollama model name to inspect.
    """
    with _ollama_client() as client:
        response = client.post("/api/show", json={"name": model})
        response.raise_for_status()
        data = response.json()

    details = data.get("details", {})
    lines = [
        f"Model: {model}",
        f"Family: {details.get('family', 'n/a')}",
        f"Parameter size: {details.get('parameter_size', 'n/a')}",
        f"Quantization: {details.get('quantization_level', 'n/a')}",
        f"Format: {details.get('format', 'n/a')}",
    ]
    modelfile = data.get("modelfile", "")
    if modelfile:
        lines.append(f"\nModelfile (first 500 chars):\n{modelfile[:500]}")
    return "\n".join(lines)


@mcp.resource("ollama://status")
def ollama_status() -> str:
    """Current Ollama server connection info."""
    return f"host={OLLAMA_HOST}, default_model={DEFAULT_MODEL}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
