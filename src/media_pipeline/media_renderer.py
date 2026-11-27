"""SRT subtitle generation and FFmpeg command construction."""

from pathlib import Path
import shutil
import subprocess

from .llm_client import ScriptScene


def format_srt_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format HH:MM:SS,mmm."""
    total_ms = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def build_srt_content(scenes: list[ScriptScene]) -> str:
    """Generate sequential SRT subtitle blocks from ScriptScene timings."""
    blocks: list[str] = []
    cursor = 0.0
    for scene in scenes:
        start = format_srt_timestamp(cursor)
        cursor += scene.duration_sec
        end = format_srt_timestamp(cursor)
        blocks.append(f"{scene.index}\n{start} --> {end}\n{scene.narration}\n")
    return "\n".join(blocks)


def write_srt(scenes: list[ScriptScene], srt_path: Path) -> Path:
    """Write generated SRT subtitles to disk."""
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text(build_srt_content(scenes), encoding="utf-8")
    return srt_path


def build_ffmpeg_command(
    image_path: Path,
    audio_path: Path,
    srt_path: Path,
    output_video: Path,
) -> list[str]:
    """Build deterministic FFmpeg command for static-image + audio + burned subtitles."""
    # Escape Windows backslashes/colons for FFmpeg subtitles filter
    escaped_srt = srt_path.as_posix().replace(":", r"\:")
    return [
        "ffmpeg",
        "-y",
        "-loop",
        "1",
        "-i",
        str(image_path),
        "-i",
        str(audio_path),
        "-vf",
        f"subtitles='{escaped_srt}'",
        "-c:v",
        "libx264",
        "-tune",
        "stillimage",
        "-c:a",
        "aac",
        "-shortest",
        str(output_video),
    ]


def render_if_ffmpeg_available(cmd: list[str]) -> bool:
    """Execute FFmpeg command when ffmpeg binary is present on PATH."""
    if not shutil.which("ffmpeg"):
        return False
    subprocess.run(cmd, check=True)
    return True
