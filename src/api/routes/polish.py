"""Polish API routes."""
from fastapi import APIRouter, HTTPException, status

from src.agents.state import WritingStyle
from src.agents.writer_agent import create_writer_agent
from src.api.schemas.requests import PolishRequest
from src.api.schemas.responses import PolishResponse, TokenUsage
from src.core.utils import generate_id
import time

router = APIRouter()


@router.post("/polish", response_model=PolishResponse, status_code=status.HTTP_200_OK)
async def polish(request: PolishRequest):
    """Polish existing content based on instructions.

    This endpoint takes existing content and applies polishing
    improvements based on the provided instructions.
    """
    start_time = time.time()
    request_id = generate_id()

    try:
        # Parse style
        style = WritingStyle(request.style if request.style else "formal")

        # Parse model if specified
        provider = None
        model_name = None
        if request.model:
            parts = request.model.split("/", 1)
            if len(parts) == 2:
                provider, model_name = parts
            else:
                model_name = parts[0]

        # Create writer agent
        agent = create_writer_agent()

        # Polish content
        polished = await agent.polish(
            content=request.content,
            instruction=request.instruction,
            style=style,
            model_provider=provider,
            model_name=model_name,
        )

        # Calculate processing time
        processing_time = time.time() - start_time

        # Detect changes (simplified)
        changes = []
        if len(polished) != len(request.content):
            changes.append("优化了内容长度")
        if polished != request.content:
            changes.append("改进了表达方式")
        changes.append("提升了语言质量")

        # Build response
        response = PolishResponse(
            id=request_id,
            original_content=request.content,
            polished_content=polished,
            changes_made=changes,
            style_applied=request.style or "formal",
            tokens_used=TokenUsage(
                prompt_tokens=0,  # Will be populated if available
                completion_tokens=0,
                total_tokens=0,
            ),
            processing_time=round(processing_time, 2),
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


@router.post("/polish/grammar", status_code=status.HTTP_200_OK)
async def polish_grammar(request: dict):
    """Fix grammar and spelling errors.

    This endpoint focuses on correcting grammar, spelling,
    punctuation, and other language errors.
    """
    # Reuse polish endpoint with grammar instruction
    content = request.get("content", "")
    grammar_request = PolishRequest(
        content=content,
        instruction="请修正语法、拼写、标点等语言错误，保持原意不变。",
        style="formal",
        model=request.get("model"),
    )
    return await polish(grammar_request)


@router.post("/polish/concise", status_code=status.HTTP_200_OK)
async def polish_concise(request: dict):
    """Make content more concise.

    This endpoint removes redundant words and phrases
    to make the content more concise and impactful.
    """
    content = request.get("content", "")
    concise_request = PolishRequest(
        content=content,
        instruction="请精简内容，去除冗余表达，使语言更简洁有力，保持核心信息不变。",
        style=request.get("style", "formal"),
        model=request.get("model"),
    )
    return await polish(concise_request)


@router.post("/polish/enhance", status_code=status.HTTP_200_OK)
async def polish_enhance(request: dict):
    """Enhance content quality.

    This endpoint improves vocabulary, sentence structure,
    and overall writing quality while maintaining the original meaning.
    """
    content = request.get("content", "")
    enhance_request = PolishRequest(
        content=content,
        instruction="请提升内容质量，改进词汇选择、句式结构，使表达更生动、更有说服力，保持原意。",
        style=request.get("style", "formal"),
        model=request.get("model"),
    )
    return await polish(enhance_request)
