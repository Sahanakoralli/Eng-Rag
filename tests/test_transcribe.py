from types import SimpleNamespace as Seg

import pytest

from engrag.ingestion.chunk import chunk_markdown
from engrag.ingestion.transcribe import segments_to_markdown


def test_timestamps_reach_the_chunks():
    segs = [Seg(start=i * 30, end=i * 30 + 29, text=f"Deadlock point {i}. " * 10) for i in range(10)]
    md = segments_to_markdown(segs, "os_class")
    chunks = chunk_markdown(md, "os_class")
    assert chunks[0].section_path == "os_class > 00:00:00 - 00:01:59"
    assert "Deadlock point 9" in chunks[-1].text


def test_silent_recording_fails():
    with pytest.raises(ValueError):
        segments_to_markdown([], "empty")
