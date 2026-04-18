# video-to-srt

Transcribe video or audio files to `.srt` subtitle files using [Groq's Whisper API](https://console.groq.com/docs/speech-to-text).

Handles video-to-audio extraction automatically via ffmpeg. Supports multiple languages and code-switching (e.g. Chinese + English in the same file).

## Requirements

- Python 3.10+
- [ffmpeg](https://ffmpeg.org/) (for video input)
- A free [Groq API key](https://console.groq.com/keys)

## Setup

```bash
pip install groq
export GROQ_API_KEY="gsk_your-key-here"
```

## Usage

```bash
python scripts/transcribe_to_srt.py input.mp4
```

This outputs `input.srt` alongside the input file.

### Options

| Flag | Description | Default |
|------|-------------|---------|
| `-o`, `--output` | Output SRT file path | `<input>.srt` |
| `-m`, `--model` | `whisper-large-v3-turbo` (faster) or `whisper-large-v3` (more accurate) | `whisper-large-v3-turbo` |
| `-l`, `--language` | ISO-639-1 language code (`en`, `zh`, `ja`, etc.) | Auto-detect |

### Examples

```bash
# Specify language for better accuracy
python scripts/transcribe_to_srt.py lecture.mp4 --language en

# Use the higher-accuracy model
python scripts/transcribe_to_srt.py interview.mp4 --model whisper-large-v3

# Custom output path
python scripts/transcribe_to_srt.py video.mp4 -o subtitles.srt

# Audio files work directly (no ffmpeg needed)
python scripts/transcribe_to_srt.py recording.mp3
```

### Supported formats

- **Video**: `.mp4`, `.mkv`, `.avi`, `.mov`, `.wmv`, `.flv`, `.mpeg`
- **Audio**: `.mp3`, `.wav`, `.flac`, `.ogg`, `.m4a`, `.mpga`, `.webm`

## Claude Code skill

This repo also works as a [Claude Code skill](https://docs.anthropic.com/en/docs/claude-code). Install it and ask Claude to "transcribe this video" -- it will handle the rest.

## Notes

- Audio is extracted at 16kHz mono to minimize upload size.
- Groq's free tier has a 25 MB audio upload limit.
- Make sure your key starts with `gsk_` (not `xai-`, which is xAI/Grok -- a different service).

## License

MIT
