"""CLI entry point for ai-media-pipeline."""

import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from media_pipeline.llm_client import generate_script_via_llm, parse_script_json
from media_pipeline.media_renderer import build_ffmpeg_command, write_srt
from media_pipeline.rss_ingest import fetch_rss_feed, parse_rss_xml

SAMPLE_RSS_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
  <channel>
    <title>Tech Digest</title>
    <item>
      <title>Python 3.13 Performance Improvements</title>
      <link>https://example.com/py313</link>
      <description>New interpreter optimizations speed up automation scripts.</description>
    </item>
    <item>
      <title>Containerized Workflows for Small Teams</title>
      <link>https://example.com/docker</link>
      <description>Docker Compose standardizes reproducible deployments.</description>
    </item>
  </channel>
</rss>
"""


def cmd_demo(output_dir: Path) -> None:
    feed_items = parse_rss_xml(SAMPLE_RSS_XML, limit=2)
    mock_llm_json = json.dumps(
        [
            {"narration": f"Headline one: {feed_items[0].title}.", "duration_sec": 4.0},
            {"narration": f"Headline two: {feed_items[1].title}.", "duration_sec": 4.5},
        ]
    )
    scenes = parse_script_json(mock_llm_json)
    srt_path = write_srt(scenes, output_dir / "demo_subtitles.srt")
    ffmpeg_cmd = build_ffmpeg_command(
        image_path=Path("assets/background.png"),
        audio_path=Path("assets/narration.mp3"),
        srt_path=srt_path,
        output_video=output_dir / "demo_output.mp4",
    )
    print(f"Parsed {len(feed_items)} RSS items -> generated {len(scenes)} timed scenes")
    print(f"SRT written: {srt_path}")
    print("FFmpeg command:", " ".join(ffmpeg_cmd))


def cmd_run(feed_url: str, output_dir: Path, limit: int) -> None:
    items = fetch_rss_feed(feed_url, limit=limit)
    scenes = generate_script_via_llm(items)
    srt_path = write_srt(scenes, output_dir / "subtitles.srt")
    script_path = output_dir / "script.json"
    script_path.write_text(
        json.dumps([scene.__dict__ for scene in scenes], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Generated {len(scenes)} scenes -> {script_path}, {srt_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="RSS-to-LLM-to-SRT/FFmpeg Media Pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Run offline RSS -> script -> SRT + FFmpeg preview")
    p_demo.add_argument("--out", type=Path, default=Path("output"))

    p_run = sub.add_parser("run", help="Fetch live RSS feed and generate LLM script + SRT")
    p_run.add_argument("--feed", default=os.getenv("RSS_FEED_URL", "https://hnrss.org/frontpage?count=3"))
    p_run.add_argument("--limit", type=int, default=3)
    p_run.add_argument("--out", type=Path, default=Path(os.getenv("OUTPUT_DIR", "output")))

    args = parser.parse_args()
    if args.command == "demo":
        cmd_demo(args.out)
    elif args.command == "run":
        cmd_run(args.feed, args.out, args.limit)


if __name__ == "__main__":
    main()
