"""Provider-agnostic OpenAI-compatible LLM script generator."""

from dataclasses import dataclass
import json
import os
from urllib import request

from .rss_ingest import FeedItem


@dataclass(frozen=True)
class ScriptScene:
    """Single timed narration and visual cue for media rendering."""

    index: int
    narration: str
    duration_sec: float


def build_prompt(items: list[FeedItem]) -> str:
    """Create a structured prompt asking the LLM for timed narration scenes."""
    bullets = "\n".join(f"- {item.title}: {item.summary[:200]}" for item in items)
    return (
        "Summarize these news items into a concise 3-scene short-video script. "
        "Return strict JSON array of objects with keys 'narration' (string) and "
        "'duration_sec' (number).\n\n"
        f"{bullets}"
    )


def parse_script_json(raw_text: str) -> list[ScriptScene]:
    """Extract and validate a JSON array of ScriptScene objects from LLM output."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = [line for line in cleaned.splitlines() if not line.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()
    data = json.loads(cleaned)
    if not isinstance(data, list) or not data:
        raise ValueError("LLM output must be a non-empty JSON list")
    return [
        ScriptScene(
            index=idx + 1,
            narration=str(entry["narration"]).strip(),
            duration_sec=max(1.0, float(entry.get("duration_sec", 4.0))),
        )
        for idx, entry in enumerate(data)
    ]


def generate_script_via_llm(
    items: list[FeedItem],
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
) -> list[ScriptScene]:
    """Call an OpenAI-compatible chat completions API using environment config."""
    key = api_key or os.getenv("LLM_API_KEY", "")
    url = base_url or os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1/chat/completions")
    model_name = model or os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    if not key:
        raise RuntimeError("LLM_API_KEY is not set; pass --demo or configure .env")

    payload = json.dumps(
        {
            "model": model_name,
            "temperature": 0.3,
            "messages": [
                {"role": "system", "content": "You return only valid JSON arrays."},
                {"role": "user", "content": build_prompt(items)},
            ],
        }
    ).encode("utf-8")
    req = request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    with request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    content = body["choices"][0]["message"]["content"]
    return parse_script_json(content)
