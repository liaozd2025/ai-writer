"""Multi-model configuration and factory for AI Writer."""
from typing import Optional

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel

from src.core.config import ModelProvider, get_settings


class ModelConfigError(Exception):
    """Raised when model configuration is invalid."""
    pass


class ModelFactory:
    """Factory for creating LLM instances based on provider configuration."""

    @staticmethod
    def create_model(
        provider: Optional[ModelProvider] = None,
        model_name: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> BaseChatModel:
        """Create a language model instance.

        Args:
            provider: The model provider (openai, anthropic, etc.)
            model_name: The specific model name
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate

        Returns:
            Configured language model instance

        Raises:
            ModelConfigError: If configuration is invalid or API key is missing
        """
        settings = get_settings()

        # Use defaults if not specified
        provider = provider or settings.default_model_provider
        model_name = model_name or settings.default_model_name

        if provider == ModelProvider.OPENAI:
            return ModelFactory._create_openai_model(
                model_name, temperature, max_tokens, settings
            )
        elif provider == ModelProvider.ANTHROPIC:
            return ModelFactory._create_anthropic_model(
                model_name, temperature, max_tokens, settings
            )
        elif provider == ModelProvider.QIANWEN:
            return ModelFactory._create_qianwen_model(
                model_name, temperature, max_tokens, settings
            )
        elif provider == ModelProvider.OLLAMA:
            return ModelFactory._create_ollama_model(
                model_name, temperature, max_tokens, settings
            )
        elif provider == ModelProvider.VOLCANO:
            return ModelFactory._create_volcano_model(
                model_name, temperature, max_tokens, settings
            )
        else:
            raise ModelConfigError(f"Unsupported provider: {provider}")

    @staticmethod
    def _create_openai_model(
        model_name: str,
        temperature: float,
        max_tokens: int,
        settings,
    ) -> ChatOpenAI:
        """Create OpenAI model instance."""
        if not settings.openai_api_key:
            raise ModelConfigError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable."
            )

        return ChatOpenAI(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

    @staticmethod
    def _create_anthropic_model(
        model_name: str,
        temperature: float,
        max_tokens: int,
        settings,
    ) -> ChatAnthropic:
        """Create Anthropic model instance."""
        if not settings.anthropic_api_key:
            raise ModelConfigError(
                "Anthropic API key is required. Set ANTHROPIC_API_KEY environment variable."
            )

        return ChatAnthropic(
            model=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=settings.anthropic_api_key,
        )

    @staticmethod
    def _create_qianwen_model(
        model_name: str,
        temperature: float,
        max_tokens: int,
        settings,
    ) -> ChatOpenAI:
        """Create Qianwen (Aliyun) model instance using OpenAI-compatible API."""
        if not settings.dashscope_api_key:
            raise ModelConfigError(
                "DashScope API key is required. Set DASHSCOPE_API_KEY environment variable."
            )

        # DashScope uses OpenAI-compatible API
        return ChatOpenAI(
            model=model_name or "qwen-max",
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=settings.dashscope_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

    @staticmethod
    def _create_ollama_model(
        model_name: str,
        temperature: float,
        max_tokens: int,
        settings,
    ) -> ChatOpenAI:
        """Create Ollama (local) model instance."""
        return ChatOpenAI(
            model=model_name or "llama2",
            temperature=temperature,
            max_tokens=max_tokens,
            api_key="ollama",  # Not used but required
            base_url=f"{settings.ollama_base_url}/v1",
        )

    @staticmethod
    def _create_volcano_model(
        model_name: str,
        temperature: float,
        max_tokens: int,
        settings,
    ) -> ChatOpenAI:
        """Create Volcano Engine (火山引擎) model instance.

        火山引擎使用 OpenAI 兼容的 API 格式。
        注意：需要在火山引擎 ARK 控制台创建推理端点(Endpoint)，
        然后使用端点 ID (如 ep-xxxxxxxxxx) 作为模型名称。
        """
        if not settings.volcano_api_key:
            raise ModelConfigError(
                "Volcano API key is required. Set VOLCANO_API_KEY environment variable."
            )

        # 优先使用配置的端点 ID，其次是传入的 model_name
        endpoint_id = settings.volcano_endpoint_id or model_name

        if not endpoint_id:
            raise ModelConfigError(
                "Volcano endpoint ID is required. "
                "Please set VOLCANO_ENDPOINT_ID in .env file "
                "or pass model parameter. "
                "You can create an endpoint in Volcano Engine ARK console: "
                "https://console.volcengine.com/ark/"
            )

        return ChatOpenAI(
            model=endpoint_id,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=settings.volcano_api_key,
            base_url=settings.volcano_base_url,
        )
