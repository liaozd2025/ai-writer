"""Unit tests for configuration module."""
import pytest
from src.core.config import ModelProvider, get_settings


def test_model_provider_enum():
    """Test ModelProvider enum values."""
    assert ModelProvider.OPENAI.value == "openai"
    assert ModelProvider.ANTHROPIC.value == "anthropic"
    assert ModelProvider.QIANWEN.value == "qianwen"
    assert ModelProvider.WENXIN.value == "wenxin"
    assert ModelProvider.OLLAMA.value == "ollama"


def test_get_settings():
    """Test get_settings function returns settings instance."""
    settings = get_settings()
    assert settings is not None
    assert settings.app_name == "AI Writer"
    assert settings.app_version == "0.1.0"


def test_settings_singleton():
    """Test that get_settings returns the same instance."""
    settings1 = get_settings()
    settings2 = get_settings()
    assert settings1 is settings2
