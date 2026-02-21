"""State definition for the writing agent."""
from enum import Enum
from typing import Annotated, Any, Dict, List, Optional, TypedDict

import operator
from langchain_core.messages import BaseMessage


class WritingStage(str, Enum):
    """Stages in the writing process."""

    IDLE = "idle"
    ANALYZING = "analyzing"
    GENERATING = "generating"
    REFINING = "refining"
    REVIEWING = "reviewing"
    COMPLETED = "completed"
    ERROR = "error"


class WritingScene(str, Enum):
    """Supported writing scenes."""

    MARKETING = "marketing"
    EMAIL = "email"
    REPORT = "report"


class WritingStyle(str, Enum):
    """Writing styles."""

    FORMAL = "formal"
    CASUAL = "casual"
    HUMOROUS = "humorous"
    PROFESSIONAL = "professional"
    ENTHUSIASTIC = "enthusiastic"
    MINIMAL = "minimal"


class TokenUsage(TypedDict):
    """Token usage information."""

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class WriterState(TypedDict):
    """State for the writing agent.

    This TypedDict defines the complete state that flows through the
    LangGraph writing workflow.
    """

    # Input parameters
    scene: WritingScene
    template: str
    context: Dict[str, Any]
    style: WritingStyle
    model_provider: Optional[str]
    model_name: Optional[str]
    version_count: int

    # State tracking
    stage: WritingStage
    current_step: int
    max_steps: int

    # Analysis results
    user_intent: Optional[str]
    requirements: List[str]
    key_messages: List[str]
    target_audience: Optional[str]
    tone_guidelines: List[str]

    # Generation results
    messages: Annotated[list[BaseMessage], operator.add]
    drafts: List[str]
    current_draft: Optional[str]

    # Refinement results
    improvements: List[str]
    polish_applied: List[str]

    # Review results
    quality_score: Optional[float]
    review_feedback: List[str]
    meets_requirements: bool

    # Output
    final_content: Optional[str]
    alternative_versions: List[str]

    # Metadata
    error_message: Optional[str]
    token_usage: TokenUsage
    start_time: Optional[str]
    end_time: Optional[str]


def create_initial_state(
    scene: WritingScene,
    template: str,
    context: Dict[str, Any],
    style: WritingStyle = WritingStyle.FORMAL,
    model_provider: Optional[str] = None,
    model_name: Optional[str] = None,
    version_count: int = 1,
) -> WriterState:
    """Create an initial state for the writing agent.

    Args:
        scene: The writing scene
        template: The template name
        context: Template context variables
        style: Writing style
        model_provider: Model provider override
        model_name: Model name override
        version_count: Number of versions to generate

    Returns:
        Initial WriterState
    """
    from src.core.utils import get_timestamp

    return WriterState(
        scene=scene,
        template=template,
        context=context,
        style=style,
        model_provider=model_provider,
        model_name=model_name,
        version_count=version_count,
        stage=WritingStage.IDLE,
        current_step=0,
        max_steps=10,
        user_intent=None,
        requirements=[],
        key_messages=[],
        target_audience=None,
        tone_guidelines=[],
        messages=[],
        drafts=[],
        current_draft=None,
        improvements=[],
        polish_applied=[],
        quality_score=None,
        review_feedback=[],
        meets_requirements=False,
        final_content=None,
        alternative_versions=[],
        error_message=None,
        token_usage=TokenUsage(
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
        ),
        start_time=get_timestamp(),
        end_time=None,
    )
