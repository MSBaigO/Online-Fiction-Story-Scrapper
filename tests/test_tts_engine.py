import pytest
from tts.engine import _split_into_chunks


# ---------------------------------------------------------------------------
# Single-paragraph / trivial inputs
# ---------------------------------------------------------------------------

def test_single_paragraph_under_limit_stays_one_chunk():
    assert _split_into_chunks("Hello world", limit=100) == ["Hello world"]


def test_empty_text_returns_empty_list():
    assert _split_into_chunks("", limit=100) == []


def test_whitespace_only_text_returns_empty_list():
    assert _split_into_chunks("   \n\n   \n\n  ", limit=100) == []


# ---------------------------------------------------------------------------
# Multiple paragraphs — fits within limit
# ---------------------------------------------------------------------------

def test_two_paragraphs_within_limit_stay_one_chunk():
    text = "Para one.\n\nPara two."
    result = _split_into_chunks(text, limit=200)
    assert result == ["Para one.\n\nPara two."]


def test_many_short_paragraphs_packed_into_one_chunk():
    paras = ["A" * 10, "B" * 10, "C" * 10]
    text = "\n\n".join(paras)
    result = _split_into_chunks(text, limit=100)
    assert len(result) == 1


# ---------------------------------------------------------------------------
# Splitting behaviour
# ---------------------------------------------------------------------------

def test_splits_when_combined_length_exceeds_limit():
    long_a = "A" * 60
    long_b = "B" * 60
    text = f"{long_a}\n\n{long_b}"
    result = _split_into_chunks(text, limit=100)
    assert len(result) == 2
    assert result[0] == long_a
    assert result[1] == long_b


def test_single_oversized_paragraph_becomes_its_own_chunk():
    para = "X" * 200
    result = _split_into_chunks(para, limit=100)
    assert result == [para]


def test_chunk_boundary_splits_between_paragraphs_not_mid_word():
    # Three paragraphs: A (50 chars) + B (50 chars) fits in limit=110,
    # adding C (50 chars) would exceed it → C should be in chunk 2.
    a, b, c = "A" * 50, "B" * 50, "C" * 50
    text = f"{a}\n\n{b}\n\n{c}"
    result = _split_into_chunks(text, limit=110)
    assert len(result) == 2
    assert c in result[1]


# ---------------------------------------------------------------------------
# Content preservation
# ---------------------------------------------------------------------------

def test_all_paragraph_content_preserved_across_chunks():
    paras = [f"Paragraph {i} content." for i in range(10)]
    text = "\n\n".join(paras)
    chunks = _split_into_chunks(text, limit=60)
    rejoined = "\n\n".join(chunks)
    for para in paras:
        assert para in rejoined


def test_chunks_rejoin_with_double_newline_separator():
    long_a = "A" * 60
    long_b = "B" * 60
    text = f"{long_a}\n\n{long_b}"
    chunks = _split_into_chunks(text, limit=100)
    assert "\n\n".join(chunks) == text
