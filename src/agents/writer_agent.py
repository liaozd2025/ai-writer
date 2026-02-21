"""Writer agent implementation using LangGraph."""
from typing import Any, Dict, List, Optional

from langgraph.graph import END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from src.agents.nodes.analyze import analyze_node
from src.agents.nodes.generate import generate_node
from src.agents.nodes.refine import polish_content, refine_node
from src.agents.nodes.review import review_node
from src.agents.state import (
    TokenUsage,
    WriterState,
    WritingScene,
    WritingStage,
    WritingStyle,
    create_initial_state,
)
from src.core.utils import generate_id, get_timestamp


def should_continue(state: WriterState) -> str:
    """Determine if the workflow should continue or end.

    Args:
        state: Current state

    Returns:
        Next node name or END
    """
    # Check for errors
    if state["stage"] == WritingStage.ERROR:
        return "end"

    # Check max steps
    if state["current_step"] >= state["max_steps"]:
        return "end"

    # Check if we have a completed draft
    if state["stage"] == WritingStage.REVIEWING and state.get("meets_requirements"):
        return "end"

    # Continue workflow
    return "continue"


def finalize_state(state: WriterState) -> WriterState:
    """Finalize the state before returning.

    Args:
        state: Current state

    Returns:
        Finalized state
    """
    state["end_time"] = get_timestamp()

    # Set final content - with fallback logic to ensure we never return None
    final_content = None

    # Try current_draft first
    if state.get("current_draft"):
        final_content = state["current_draft"]
    # Fallback to last draft in drafts list
    elif state.get("drafts") and len(state["drafts"]) > 0:
        final_content = state["drafts"][-1]
    # Last resort: use error message or empty string
    else:
        error_msg = state.get("error_message", "")
        if error_msg:
            final_content = f"[生成失败: {error_msg}]"
        else:
            final_content = "[生成失败: 未能生成有效内容]"

    state["final_content"] = final_content
    state["alternative_versions"] = state.get("drafts", [])[1:] if state.get("drafts") else []

    # Update stage
    if state["stage"] != WritingStage.ERROR:
        state["stage"] = WritingStage.COMPLETED

    return state


class WriterAgent:
    """Writing agent using LangGraph for orchestration."""

    def __init__(self):
        """Initialize the writer agent."""
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.

        Returns:
            Compiled StateGraph
        """
        # Create workflow
        workflow = StateGraph(WriterState)

        # Add nodes
        workflow.add_node("analyze", analyze_node)
        workflow.add_node("generate", generate_node)
        workflow.add_node("refine", refine_node)
        workflow.add_node("review", review_node)
        workflow.add_node("finalize", finalize_state)

        # Add edges
        workflow.set_entry_point("analyze")
        workflow.add_edge("analyze", "generate")
        workflow.add_edge("generate", "refine")
        workflow.add_edge("refine", "review")

        # Conditional edge from review
        workflow.add_conditional_edges(
            "review",
            should_continue,
            {
                "continue": "generate",  # Generate again if needed
                "end": "finalize",
            },
        )

        workflow.add_edge("finalize", END)

        # Compile with memory saver
        memory = MemorySaver()
        return workflow.compile(checkpointer=memory)

    async def write(
        self,
        scene: WritingScene,
        template: str,
        context: Dict[str, Any],
        style: WritingStyle = WritingStyle.FORMAL,
        model_provider: Optional[str] = None,
        model_name: Optional[str] = None,
        version_count: int = 1,
        thread_id: Optional[str] = None,
    ) -> WriterState:
        """Execute the writing workflow.

        Args:
            scene: Writing scene (marketing, email, report)
            template: Template name
            context: Template context variables
            style: Writing style
            model_provider: Model provider override
            model_name: Model name override
            version_count: Number of versions to generate
            thread_id: Thread ID for persistence

        Returns:
            Final writer state
        """
        # Create initial state
        initial_state = create_initial_state(
            scene=scene,
            template=template,
            context=context,
            style=style,
            model_provider=model_provider,
            model_name=model_name,
            version_count=version_count,
        )

        # Generate thread ID if not provided
        if thread_id is None:
            thread_id = generate_id()

        # Execute graph
        config = {"configurable": {"thread_id": thread_id}}
        result = await self.graph.ainvoke(initial_state, config)

        return result

    async def polish(
        self,
        content: str,
        instruction: str,
        style: WritingStyle = WritingStyle.FORMAL,
        model_provider: Optional[str] = None,
        model_name: Optional[str] = None,
    ) -> str:
        """Polish existing content.

        Args:
            content: Content to polish
            instruction: Polishing instruction
            style: Target style
            model_provider: Model provider override
            model_name: Model name override

        Returns:
            Polished content
        """
        return await polish_content(
            content=content,
            instruction=instruction,
            style=style.value,
            model_provider=model_provider,
            model_name=model_name,
        )


def create_writer_agent() -> WriterAgent:
    """Factory function to create a writer agent.

    Returns:
        Configured WriterAgent instance
    """
    return WriterAgent()
