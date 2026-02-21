"""Writing API routes."""
import time
from typing import Optional

from fastapi import APIRouter, HTTPException, status

from src.agents.state import WritingScene, WritingStyle
from src.agents.writer_agent import create_writer_agent
from src.api.schemas.requests import WriteRequest
from src.api.schemas.responses import TokenUsage, WriteResponse
from src.core.config import ModelProvider, get_settings
from src.core.utils import generate_id

router = APIRouter()

# Model mapping
MODEL_MAPPING = {
    "openai/gpt-4": (ModelProvider.OPENAI, "gpt-4"),
    "openai/gpt-4-turbo": (ModelProvider.OPENAI, "gpt-4-turbo-preview"),
    "openai/gpt-3.5-turbo": (ModelProvider.OPENAI, "gpt-3.5-turbo"),
    "anthropic/claude-3-opus": (ModelProvider.ANTHROPIC, "claude-3-opus-20240229"),
    "anthropic/claude-3-sonnet": (ModelProvider.ANTHROPIC, "claude-3-sonnet-20240229"),
    "anthropic/claude-3-haiku": (ModelProvider.ANTHROPIC, "claude-3-haiku-20240307"),
    "qianwen/qwen-max": (ModelProvider.QIANWEN, "qwen-max"),
    "qianwen/qwen-plus": (ModelProvider.QIANWEN, "qwen-plus"),
    "qianwen/qwen-turbo": (ModelProvider.QIANWEN, "qwen-turbo"),
    "volcano/doubao-pro": (ModelProvider.VOLCANO, "doubao-pro-32k"),
    "volcano/doubao-lite": (ModelProvider.VOLCANO, "doubao-lite-32k"),
    "volcano/doubao-vision": (ModelProvider.VOLCANO, "doubao-vision-pro-32k"),
}


def parse_model_string(model_str: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """Parse model string into provider and model name.

    Args:
        model_str: Model string in format "provider/model_name"

    Returns:
        Tuple of (provider, model_name) or (None, None) if not specified
    """
    if not model_str:
        return None, None

    if model_str in MODEL_MAPPING:
        provider, model_name = MODEL_MAPPING[model_str]
        return provider.value, model_name

    # Try to parse as provider/model_name
    if "/" in model_str:
        parts = model_str.split("/", 1)
        return parts[0], parts[1]

    # Assume it's just a model name, use default provider
    return None, model_str


@router.post("/write", response_model=WriteResponse, status_code=status.HTTP_200_OK)
async def write(request: WriteRequest):
    """Generate content based on the request parameters.

    This endpoint uses the LangGraph writing agent to generate content
    based on the specified scene, template, and context.
    """
    start_time = time.time()
    request_id = generate_id()

    try:
        # Parse scene and style
        scene = WritingScene(request.scene)
        style = WritingStyle(request.style)

        # Parse model if specified
        provider, model_name = parse_model_string(request.model)

        # Create writer agent
        agent = create_writer_agent()

        # Execute writing workflow
        result = await agent.write(
            scene=scene,
            template=request.template,
            context=request.context,
            style=style,
            model_provider=provider,
            model_name=model_name,
            version_count=request.version_count,
            thread_id=request_id,
        )

        # Calculate processing time
        processing_time = time.time() - start_time

        # Build response
        settings = get_settings()
        model_used = request.model or f"{settings.default_model_provider.value}/{settings.default_model_name}"

        # Get alternative versions
        versions = result.get("alternative_versions", [])
        if not versions and len(result.get("drafts", [])) > 1:
            versions = result["drafts"][1:]

        response = WriteResponse(
            id=request_id,
            content=result.get("final_content") or result.get("current_draft", ""),
            versions=versions,
            scene=request.scene,
            template=request.template,
            style=request.style,
            model_used=model_used,
            tokens_used=TokenUsage(
                prompt_tokens=result["token_usage"]["prompt_tokens"],
                completion_tokens=result["token_usage"]["completion_tokens"],
                total_tokens=result["token_usage"]["total_tokens"],
            ),
            finish_reason="completed" if not result.get("error_message") else "error",
            processing_time=round(processing_time, 2),
            quality_score=result.get("quality_score"),
        )

        return response

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "invalid_request", "message": str(e)},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "internal_error", "message": str(e), "request_id": request_id},
        )


@router.post("/write/continue", status_code=status.HTTP_200_OK)
async def continue_writing(request: dict):
    """Continue writing from existing content.

    This endpoint takes existing content and continues writing
    based on the context and requirements.
    """
    # TODO: Implement continue writing functionality
    return {"status": "not_implemented"}


@router.post("/write/versions", status_code=status.HTTP_200_OK)
async def generate_versions(request: dict):
    """Generate multiple versions of content.

    This endpoint generates multiple alternative versions
    of the same content with different approaches.
    """
    # TODO: Implement multi-version generation
    return {"status": "not_implemented"}
