"""Audio/video -> timestamped Markdown transcript (faster-whisper, runs locally, no API cost).

Each few minutes of speech gets its own heading, so the normal chunker keeps the time range with every chunk
and answers can point to the moment in the recording.
"""
from pathlib import Path

from engrag.config import settings

VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".webm", ".avi"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".opus", ".aac"}
MEDIA_EXTS = VIDEO_EXTS | AUDIO_EXTS

_model = None


def _load_model():
    global _model
    if _model is None:
        try:
            from faster_whisper import WhisperModel
        except ImportError as e:
            raise RuntimeError("faster-whisper is not installed. Run: pip install -r requirements.txt") from e
        _model = WhisperModel(settings.whisper_model, device="auto", compute_type="int8")
    return _model


def _clock(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def segments_to_markdown(segments, title: str, window: float = 120, max_chars: int = 2000) -> str:
    """segments: objects with .start, .end (seconds) and .text, in order."""
    parts, texts, start, end = [f"# {title}"], [], 0.0, 0.0

    def flush():
        if texts:
            parts.append(f"## {_clock(start)} - {_clock(end)}\n\n{' '.join(texts)}")
            texts.clear()

    for seg in segments:
        text = seg.text.strip()
        if not text:
            continue
        if texts and (seg.end - start > window or sum(map(len, texts)) + len(text) > max_chars):
            flush()
        if not texts:
            start = seg.start
        texts.append(text)
        end = seg.end
    flush()
    if len(parts) == 1:
        raise ValueError("no speech found in this recording")
    return "\n\n".join(parts) + "\n"


def transcribe(path: Path) -> str:
    segments, _info = _load_model().transcribe(
        str(path), language=settings.whisper_language or None,
        task=settings.whisper_task, vad_filter=True)  # vad_filter skips silence
    return segments_to_markdown(segments, path.stem)
