# AI Media Automation Pipeline

Modular Python pipeline that turns RSS/Atom news feeds into structured short-video scripts via OpenAI-compatible **LLM APIs**, generates timed **.srt** subtitles, and builds reproducible **FFmpeg** rendering commands.

## Architecture

```text
RSS/Atom Feed ──▶ rss_ingest.py ──▶ llm_client.py (OpenAI-compatible REST)
                                         │
                                         ▼
                               media_renderer.py (.srt + FFmpeg CLI)
```

## Quickstart (Offline Demo, Zero Dependencies)

```bash
python cli.py demo
```

## Live Feed + LLM Script Generation

```bash
cp .env.example .env   # Add your LLM_API_KEY
python cli.py run --feed "https://hnrss.org/frontpage?count=3" --limit 3
```

Or run inside Docker (includes `ffmpeg`):

```bash
docker build -t ai-media-pipeline .
docker run --rm -v "$(pwd)/output:/app/output" ai-media-pipeline
```

## Tests

```bash
python -m unittest discover -s tests -v
```
