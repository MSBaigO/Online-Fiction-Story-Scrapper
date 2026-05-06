import pytest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from tts.orchestrator import _chapter_number, _chapter_txt_files, convert_chapters_to_audio


# ---------------------------------------------------------------------------
# _chapter_number
# ---------------------------------------------------------------------------

def test_chapter_number_basic():
    assert _chapter_number("chapter_1") == 1


def test_chapter_number_large_value():
    assert _chapter_number("chapter_999") == 999


def test_chapter_number_returns_zero_for_missing_underscore():
    assert _chapter_number("prologue") == 0


def test_chapter_number_returns_zero_for_non_numeric_suffix():
    assert _chapter_number("chapter_abc") == 0


def test_chapter_number_returns_zero_for_empty_stem():
    assert _chapter_number("") == 0


# ---------------------------------------------------------------------------
# _chapter_txt_files
# ---------------------------------------------------------------------------

def test_chapter_txt_files_returned_in_numeric_order(tmp_path):
    (tmp_path / "chapter_3.txt").write_text("c3")
    (tmp_path / "chapter_1.txt").write_text("c1")
    (tmp_path / "chapter_10.txt").write_text("c10")
    (tmp_path / "chapter_2.txt").write_text("c2")
    files = _chapter_txt_files(str(tmp_path))
    assert [f.name for f in files] == [
        "chapter_1.txt", "chapter_2.txt", "chapter_3.txt", "chapter_10.txt"
    ]


def test_chapter_txt_files_ignores_non_txt_files(tmp_path):
    (tmp_path / "chapter_1.txt").write_text("content")
    (tmp_path / "chapter_1.mp3").write_bytes(b"audio")
    files = _chapter_txt_files(str(tmp_path))
    assert all(f.suffix == ".txt" for f in files)


def test_chapter_txt_files_ignores_non_chapter_txt_files(tmp_path):
    (tmp_path / "chapter_1.txt").write_text("content")
    (tmp_path / "notes.txt").write_text("notes")
    files = _chapter_txt_files(str(tmp_path))
    assert len(files) == 1
    assert files[0].name == "chapter_1.txt"


def test_chapter_txt_files_empty_folder_returns_empty_list(tmp_path):
    assert _chapter_txt_files(str(tmp_path)) == []


# ---------------------------------------------------------------------------
# convert_chapters_to_audio
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_convert_raises_when_text_folder_missing(tmp_path, monkeypatch):
    monkeypatch.setattr("tts.orchestrator.OUTPUT_ROOT", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="Text folder not found"):
        await convert_chapters_to_audio(url="https://example.com/fiction/my-story")


@pytest.mark.asyncio
async def test_convert_raises_when_no_txt_files_in_folder(tmp_path, monkeypatch):
    monkeypatch.setattr("tts.orchestrator.OUTPUT_ROOT", str(tmp_path))
    # Create text folder but leave it empty
    text_folder = tmp_path / "My Story" / "text"
    text_folder.mkdir(parents=True)
    with pytest.raises(FileNotFoundError, match="No chapter_\\*.txt files found"):
        await convert_chapters_to_audio(url="https://example.com/fiction/my-story")


@pytest.mark.asyncio
async def test_convert_skips_empty_chapter_files(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("tts.orchestrator.OUTPUT_ROOT", str(tmp_path))
    text_folder = tmp_path / "My Story" / "text"
    text_folder.mkdir(parents=True)
    (text_folder / "chapter_1.txt").write_text("   ", encoding="utf-8")

    with patch("tts.orchestrator.synthesize", new_callable=AsyncMock) as mock_synth:
        result = await convert_chapters_to_audio(url="https://example.com/fiction/my-story")

    mock_synth.assert_not_awaited()
    assert result == []


@pytest.mark.asyncio
async def test_convert_calls_synthesize_for_each_chapter(tmp_path, monkeypatch):
    monkeypatch.setattr("tts.orchestrator.OUTPUT_ROOT", str(tmp_path))
    text_folder = tmp_path / "My Story" / "text"
    text_folder.mkdir(parents=True)
    (text_folder / "chapter_1.txt").write_text("Chapter one text.", encoding="utf-8")
    (text_folder / "chapter_2.txt").write_text("Chapter two text.", encoding="utf-8")

    with patch("tts.orchestrator.synthesize", new_callable=AsyncMock) as mock_synth:
        result = await convert_chapters_to_audio(url="https://example.com/fiction/my-story")

    assert mock_synth.await_count == 2
    assert len(result) == 2


@pytest.mark.asyncio
async def test_convert_respects_chapters_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("tts.orchestrator.OUTPUT_ROOT", str(tmp_path))
    text_folder = tmp_path / "My Story" / "text"
    text_folder.mkdir(parents=True)
    for i in range(1, 6):
        (text_folder / f"chapter_{i}.txt").write_text(f"Chapter {i} text.", encoding="utf-8")

    with patch("tts.orchestrator.synthesize", new_callable=AsyncMock) as mock_synth:
        result = await convert_chapters_to_audio(
            url="https://example.com/fiction/my-story", chapters=2
        )

    assert mock_synth.await_count == 2
    assert len(result) == 2
