"""Utility functions for AI Writer."""
import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional


def generate_id() -> str:
    """Generate a unique ID."""
    return str(uuid.uuid4())


def get_timestamp() -> str:
    """Get current ISO timestamp."""
    return datetime.utcnow().isoformat()


def count_tokens(text: str, approximate: bool = True) -> int:
    """Count tokens in text.

    Args:
        text: The text to count tokens for
        approximate: If True, use approximate count (words * 1.3)

    Returns:
        Estimated token count
    """
    if approximate:
        # Rough approximation: 1 token ≈ 0.75 words
        return int(len(text.split()) * 1.3)
    return len(text)


def truncate_text(text: str, max_tokens: int, suffix: str = "...") -> str:
    """Truncate text to fit within token limit.

    Args:
        text: Text to truncate
        max_tokens: Maximum number of tokens
        suffix: Suffix to add when truncating

    Returns:
        Truncated text
    """
    words = text.split()
    max_words = int(max_tokens / 1.3)  # Approximate

    if len(words) <= max_words:
        return text

    return " ".join(words[:max_words]) + suffix


def sanitize_text(text: str) -> str:
    """Sanitize text by removing control characters and normalizing whitespace.

    Args:
        text: Text to sanitize

    Returns:
        Sanitized text
    """
    # Remove control characters except newlines and tabs
    text = "".join(char for char in text if ord(char) >= 32 or char in "\n\t\r")
    # Normalize whitespace
    text = re.sub(r" +", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_variables(template: str) -> List[str]:
    """Extract variable names from a template string.

    Args:
        template: Template string with {variable} placeholders

    Returns:
        List of variable names
    """
    pattern = r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}"
    return re.findall(pattern, template)


def format_template(template: str, variables: Dict[str, Any]) -> str:
    """Format a template string with variables.

    Args:
        template: Template string
        variables: Dictionary of variable values

    Returns:
        Formatted string
    """
    try:
        return template.format(**variables)
    except KeyError as e:
        missing_key = str(e).strip("'")
        raise ValueError(f"Missing template variable: {missing_key}")


def merge_dicts(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Merge two dictionaries, with override taking precedence.

    Args:
        base: Base dictionary
        override: Dictionary with override values

    Returns:
        Merged dictionary
    """
    result = base.copy()
    result.update(override)
    return result


def chunk_list(items: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split a list into chunks of specified size.

    Args:
        items: List to chunk
        chunk_size: Size of each chunk

    Returns:
        List of chunks
    """
    return [items[i : i + chunk_size] for i in range(0, len(items), chunk_size)]


def safe_get(dictionary: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Safely get a value from a dictionary.

    Args:
        dictionary: Dictionary to search
        key: Key to look up
        default: Default value if key not found

    Returns:
        Value or default
    """
    if dictionary is None:
        return default
    return dictionary.get(key, default)
