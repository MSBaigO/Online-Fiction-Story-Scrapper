import os
import pytest
from utils.io import ensure_folder, save_chapter


# ---------------------------------------------------------------------------
# ensure_folder
# ---------------------------------------------------------------------------

def test_ensure_folder_creates_directory(tmp_path):
    target = str(tmp_path / "new_folder")
    ensure_folder(target)
    assert os.path.isdir(target)


def test_ensure_folder_creates_nested_directories(tmp_path):
    target = str(tmp_path / "a" / "b" / "c")
    ensure_folder(target)
    assert os.path.isdir(target)


def test_ensure_folder_existing_directory_does_not_raise(tmp_path):
    ensure_folder(str(tmp_path))  # already exists — must not raise


# ---------------------------------------------------------------------------
# save_chapter
# ---------------------------------------------------------------------------

def test_save_chapter_creates_file(tmp_path):
    save_chapter(str(tmp_path), "1", "Some content.")
    assert (tmp_path / "chapter_1.txt").exists()


def test_save_chapter_writes_correct_content(tmp_path):
    save_chapter(str(tmp_path), "42", "Hello world")
    content = (tmp_path / "chapter_42.txt").read_text(encoding="utf-8")
    assert content == "Hello world"


def test_save_chapter_filename_uses_chapter_number(tmp_path):
    save_chapter(str(tmp_path), "7", "text")
    assert (tmp_path / "chapter_7.txt").exists()


def test_save_chapter_overwrites_existing_file(tmp_path):
    save_chapter(str(tmp_path), "1", "original")
    save_chapter(str(tmp_path), "1", "updated")
    content = (tmp_path / "chapter_1.txt").read_text(encoding="utf-8")
    assert content == "updated"


def test_save_chapter_string_chapter_number_used_verbatim(tmp_path):
    save_chapter(str(tmp_path), "010", "text")
    assert (tmp_path / "chapter_010.txt").exists()
