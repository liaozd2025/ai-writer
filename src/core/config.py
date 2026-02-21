"""Core configuration module for AI Writer."""
from enum import Enum
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ModelProvider(str, Enum):
    """Supported model providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    QIANWEN = "qianwen"
    WENXIN = "wenxin"
    VOLCANO = "volcano"
    OLLAMA = "ollama"


class LogLevel(str, Enum):
    """Log levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App settings
    app_name: str = Field(default="AI Writer", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: LogLevel = Field(default=LogLevel.INFO, alias="LOG_LEVEL")

    # Server settings
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")

    # Default model settings
    default_model_provider: ModelProvider = Field(
        default=ModelProvider.VOLCANO, alias="DEFAULT_MODEL_PROVIDER"
    )
    default_model_name: str = Field(default="doubao-pro-32k", alias="DEFAULT_MODEL_NAME")

    # OpenAI settings
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    openai_base_url: Optional[str] = Field(
        default="https://api.openai.com/v1", alias="OPENAI_BASE_URL"
    )

    # Anthropic settings
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")

    # Qianwen (Aliyun) settings
    dashscope_api_key: Optional[str] = Field(default=None, alias="DASHSCOPE_API_KEY")

    # Wenxin (Baidu) settings
    wenxin_api_key: Optional[str] = Field(default=None, alias="WENXIN_API_KEY")
    wenxin_secret_key: Optional[str] = Field(default=None, alias="WENXIN_SECRET_KEY")

    # Ollama settings
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")

    # Volcano Engine (火山引擎) settings
    volcano_api_key: Optional[str] = Field(default=None, alias="VOLCANO_API_KEY")
    volcano_base_url: str = Field(
        default="https://ark.cn-beijing.volces.com/api/v3", alias="VOLCANO_BASE_URL"
    )
    # 火山引擎推理端点 ID (在 ARK 控制台创建，格式: ep-xxxxxxxxxx)
    volcano_endpoint_id: Optional[str] = Field(default=None, alias="VOLCANO_ENDPOINT_ID")

    # LangSmith settings (optional)
    langchain_tracing_v2: bool = Field(default=False, alias="LANGCHAIN_TRACING_V2")
    langchain_endpoint: Optional[str] = Field(default=None, alias="LANGCHAIN_ENDPOINT")
    langchain_api_key: Optional[str] = Field(default=None, alias="LANGCHAIN_API_KEY")
    langchain_project: Optional[str] = Field(default=None, alias="LANGCHAIN_PROJECT")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
