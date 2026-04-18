---
name: video-to-srt
description: "Transcribe video or audio files to SRT subtitle files using Groq's Whisper API. Use this skill whenever the user wants to generate subtitles, captions, or transcriptions from video/audio files, convert speech to SRT/subtitle format, or mentions transcribing media files. Also trigger when the user mentions Groq Whisper transcription, adding subtitles to videos, or generating .srt files from recordings."
---

# Video/Audio to SRT Transcription

Transcribe video or audio files into `.srt` subtitle files using Groq's Whisper API. Handles video-to-audio extraction automatically via ffmpeg.

## Prerequisites

- `groq` Python package (`pip install groq`)
- `ffmpeg` installed and on PATH
- `GROQ_API_KEY` environment variable set (get a free key at https://console.groq.com/keys — keys start with `gsk_`)

## How to use

Run the bundled script relative to this skill's directory:

```bash
python <skill-dir>/scripts/transcribe_to_srt.py <input_file> [options]
```

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output` | Output SRT file path | Same name as input with `.srt` extension |
| `-m`, `--model` | Whisper model (`whisper-large-v3-turbo` or `whisper-large-v3`) | `whisper-large-v3-turbo` |
| `-l`, `--language` | Language code (ISO-639-1: `en`, `zh`, `ja`, etc.) | Auto-detect |

### Supported formats

- **Video**: .mp4, .mkv, .avi, .mov, .wmv, .flv, .mpeg (auto-extracts audio first)
- **Audio**: .mp3, .wav, .flac, .ogg, .m4a, .mpga, .webm

### Workflow

1. **Confirm the input file** — check the file exists and note its format/size.
2. **Check file size** — Groq's free tier has a 25MB limit. If the extracted audio might exceed this, warn the user and consider splitting.
3. **Run the script** with appropriate options.
4. **Report results** — show the output path and number of segments generated.

### Examples

```bash
# Basic — transcribe a video, outputs video.srt next to the input
python <skill-dir>/scripts/transcribe_to_srt.py /path/to/video.mp4

# Specify language for better accuracy
python <skill-dir>/scripts/transcribe_to_srt.py video.mp4 --language zh

# Use the higher-accuracy model
python <skill-dir>/scripts/transcribe_to_srt.py video.mp4 --model whisper-large-v3

# Custom output path
python <skill-dir>/scripts/transcribe_to_srt.py video.mp4 -o my_subtitles.srt

# Audio file directly (no ffmpeg needed)
python <skill-dir>/scripts/transcribe_to_srt.py recording.mp3
```

## Important notes

- The script extracts audio at 16kHz mono to minimize file size before uploading.
- `whisper-large-v3-turbo` is faster; `whisper-large-v3` is more accurate (lower word error rate).
- Mixed-language audio (e.g. Chinese + English) works well — Whisper handles code-switching natively.
- If you get an auth error, verify the key starts with `gsk_` (not `xai-`, which is xAI/Grok — a different service).
