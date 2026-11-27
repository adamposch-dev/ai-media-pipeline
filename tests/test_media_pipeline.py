"""Unit tests for RSS ingestion, LLM JSON script parsing, SRT generation, and FFmpeg args."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from media_pipeline.llm_client import ScriptScene, parse_script_json
from media_pipeline.media_renderer import build_ffmpeg_command, build_srt_content, format_srt_timestamp, write_srt
from media_pipeline.rss_ingest import parse_rss_xml


class TestMediaPipeline(unittest.TestCase):
    def test_parse_rss_xml(self) -> None:
        xml = """<rss><channel><item><title>Test News</title><link>https://ex.com</link><description>Body</description></item></channel></rss>"""
        items = parse_rss_xml(xml, limit=5)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Test News")

    def test_parse_script_json_strips_markdown_fences(self) -> None:
        raw = '```json\n[{"narration": "Hello world", "duration_sec": 3.5}]\n```'
        scenes = parse_script_json(raw)
        self.assertEqual(scenes, [ScriptScene(index=1, narration="Hello world", duration_sec=3.5)])

    def test_srt_formatting_and_ffmpeg_command(self) -> None:
        self.assertEqual(format_srt_timestamp(65.25), "00:01:05,250")
        scenes = [
            ScriptScene(index=1, narration="First line", duration_sec=2.5),
            ScriptScene(index=2, narration="Second line", duration_sec=3.0),
        ]
        srt = build_srt_content(scenes)
        self.assertIn("00:00:00,000 --> 00:00:02,500", srt)
        self.assertIn("00:00:02,500 --> 00:00:05,500", srt)

        with tempfile.TemporaryDirectory() as tmp:
            srt_path = write_srt(scenes, Path(tmp) / "sub.srt")
            self.assertTrue(srt_path.exists())
            cmd = build_ffmpeg_command(Path("bg.png"), Path("voice.mp3"), srt_path, Path("out.mp4"))
            self.assertEqual(cmd[0], "ffmpeg")
            self.assertIn("libx264", cmd)


if __name__ == "__main__":
    unittest.main()
