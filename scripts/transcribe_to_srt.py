"""
Transcribe video/audio to SRT subtitles using Groq's Whisper API.

Usage:
    python transcribe_to_srt.py input_video.mp4
    python transcribe_to_srt.py input_video.mp4 --language zh
    python transcribe_to_srt.py input_audio.mp3 --model whisper-large-v3

Requirements:
    pip install groq
    ffmpeg must be installed (for video-to-audio conversion)

Set your API key:
    export GROQ_API_KEY="your-api-key-here"
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from groq import Groq


AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".mpga", ".webm"}
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".mpeg"}


def extract_audio(video_path: str, output_path: str) -> None:
    """Extract audio from video using ffmpeg."""
    cmd = [
        "ffmpeg", "-i", video_path,
        "-vn",                  # no video
        "-acodec", "libmp3lame",
        "-ar", "16000",         # 16kHz (Groq downsamples anyway)
        "-ac", "1",             # mono
        "-y",                   # overwrite
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ffmpeg error: {result.stderr}", file=sys.stderr)
        sys.exit(1)


def format_timestamp(seconds: float) -> str:
    """Convert seconds to SRT timestamp format: HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def transcribe(audio_path: str, model: str, language: str | None) -> dict:
    """Send audio to Groq Whisper API and get segments with timestamps."""
    client = Groq()

    with open(audio_path, "rb") as f:
        params = {
            "file": (os.path.basename(audio_path), f),
            "model": model,
            "response_format": "verbose_json",
            "timestamp_granularities": ["segment"],
            "temperature": 0.0,
        }
        if language:
            params["language"] = language

        result = client.audio.transcriptions.create(**params)

    return result


def segments_to_srt(segments: list[dict]) -> str:
    """Convert transcription segments to SRT format."""
    lines = []
    for i, seg in enumerate(segments, start=1):
        start = format_timestamp(seg["start"])
        end = format_timestamp(seg["end"])
        text = seg["text"].strip()
        lines.append(f"{i}\n{start} --> {end}\n{text}\n")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Transcribe video/audio to SRT using Groq Whisper API")
    parser.add_argument("input", help="Path to video or audio file")
    parser.add_argument("-o", "--output", help="Output SRT file path (default: same name as input with .srt)")
    parser.add_argument("-m", "--model", default="whisper-large-v3-turbo",
                        choices=["whisper-large-v3-turbo", "whisper-large-v3"],
                        help="Whisper model to use (default: whisper-large-v3-turbo)")
    parser.add_argument("-l", "--language", default=None,
                        help="Language code in ISO-639-1 format (e.g., en, zh, ja)")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    # Determine output path
    output_path = args.output or str(input_path.with_suffix(".srt"))

    # Check if we need to extract audio from video
    suffix = input_path.suffix.lower()
    if suffix in VIDEO_EXTENSIONS:
        print(f"Extracting audio from {input_path}...")
        tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        tmp.close()
        try:
            extract_audio(str(input_path), tmp.name)
            audio_path = tmp.name
            print("Audio extracted. Transcribing...")
            result = transcribe(audio_path, args.model, args.language)
        finally:
            os.unlink(tmp.name)
    elif suffix in AUDIO_EXTENSIONS:
        audio_path = str(input_path)
        print("Transcribing...")
        result = transcribe(audio_path, args.model, args.language)
    else:
        print(f"Error: unsupported file type: {suffix}", file=sys.stderr)
        print(f"Supported: {sorted(VIDEO_EXTENSIONS | AUDIO_EXTENSIONS)}", file=sys.stderr)
        sys.exit(1)

    # Extract segments and generate SRT
    segments = result.segments
    if not segments:
        print("Warning: no segments returned from transcription.", file=sys.stderr)
        sys.exit(1)

    srt_content = segments_to_srt([
        {"start": s["start"], "end": s["end"], "text": s["text"]} if isinstance(s, dict)
        else {"start": s.start, "end": s.end, "text": s.text}
        for s in segments
    ])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt_content)

    print(f"SRT file saved to: {output_path}")
    print(f"Total segments: {len(segments)}")


if __name__ == "__main__":
    main()
