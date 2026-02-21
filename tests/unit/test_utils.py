"""Unit tests for utility functions."""
import pytest
from src.core.utils import (
    count_tokens,
    extract_variables,
    format_template,
    generate_id,
    get_timestamp,
    sanitize_text,
    truncate_text,
)


def test_generate_id():
    """Test generate_id creates unique IDs."""
    id1 = generate_id()
    id2 = generate_id()
    assert id1 != id2
    assert len(id1) == 36  # UUID length


def test_get_timestamp():
    """Test get_timestamp returns ISO format."""
    ts = get_timestamp()
    assert "T" in ts or "-" in ts


def test_count_tokens():
    """Test count_tokens estimates correctly."""
    text = "This is a test sentence with eight words."
    tokens = count_tokens(text)
    assert tokens > 0


def test_truncate_text():
    """Test truncate_text limits length."""
    long_text = "word " * 100
    truncated = truncate_text(long_text, max_tokens=50)
    assert len(truncated) < len(long_text)
    assert "..." in truncated


def test_sanitize_text():
    """Test sanitize_text cleans input."""
    dirty_text = "Hello  \n\n\n  World   "
    clean = sanitize_text(dirty_text)
    assert "  " not in clean


def test_extract_variables():
    """Test extract_variables finds placeholders."""
    template = "Hello {name}, welcome to {place}!"
    vars = extract_variables(template)
    assert "name" in vars
    assert "place" in vars


def test_format_template():
    """Test format_template substitutes values."""
    template = "Hello {name}!"
    result = format_template(template, {"name": "World"})
    assert result == "Hello World!"


def test_format_template_missing_variable():
    """Test format_template raises error for missing variable."""
    template = "Hello {name}!"
    with pytest.raises(ValueError) as exc_info:
        format_template(template, {"wrong": "World"})
    assert "Missing template variable" in str(exc_info.value)
