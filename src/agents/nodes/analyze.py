"""Analysis node for the writing agent."""
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.state import WriterState, WritingStage
from src.core.models import ModelFactory


ANALYSIS_SYSTEM_PROMPT = """你是一位专业的写作需求分析师。你的任务是深入理解用户的写作需求，提取关键信息，为后续的内容生成提供清晰的指导。

请分析以下方面：
1. 用户意图：用户想要达成什么目标？
2. 目标受众：内容是给谁看的？他们的特点、需求、痛点是什么？
3. 核心信息：必须传达的关键信息有哪些？
4. 语气语调：应该使用什么样的语气？（正式/轻松/幽默/专业/热情/极简）
5. 内容要求：篇幅、格式、必须包含的要素

输出格式要求：
请用JSON格式输出分析结果，包含以下字段：
- user_intent: 用户意图描述
- target_audience: 目标受众分析
- key_messages: 核心信息列表（数组）
- tone_guidelines: 语气指导原则列表（数组）
- content_requirements: 内容要求列表（数组）
- success_criteria: 成功标准（如何衡量内容是否有效）
"""


def analyze_node(state: WriterState) -> WriterState:
    """Analyze the user's writing requirements.

    This node processes the input context and extracts:
    - User intent and goals
    - Target audience characteristics
    - Key messages to convey
    - Tone and style guidelines
    - Content requirements

    Args:
        state: Current writer state

    Returns:
        Updated state with analysis results
    """
    # Update state
    state["stage"] = WritingStage.ANALYZING
    state["current_step"] += 1

    try:
        # Create model instance
        model = ModelFactory.create_model(
            provider=state.get("model_provider"),
            model_name=state.get("model_name"),
            temperature=0.3,  # Lower temperature for analysis
        )

        # Prepare context for analysis
        context_str = "\n".join([f"{k}: {v}" for k, v in state["context"].items()])

        # Create messages
        messages = [
            SystemMessage(content=ANALYSIS_SYSTEM_PROMPT),
            HumanMessage(
                content=f"请分析以下写作需求：\n\n场景：{state['scene']}\n模板：{state['template']}\n风格：{state['style']}\n\n上下文信息：\n{context_str}"
            ),
        ]

        # Get analysis from model
        response = model.invoke(messages)

        # Parse analysis results (response should be JSON)
        import json

        content = response.content
        # Try to extract JSON from the response
        try:
            # Find JSON in the response
            start_idx = content.find("{")
            end_idx = content.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx : end_idx + 1]
                analysis = json.loads(json_str)
            else:
                analysis = json.loads(content)
        except json.JSONDecodeError:
            # Fallback: parse manually
            analysis = {
                "user_intent": "基于模板要求生成内容",
                "target_audience": state["context"].get("target_audience", "通用读者"),
                "key_messages": ["传达核心信息", "满足场景需求"],
                "tone_guidelines": ["遵循指定的写作风格"],
                "content_requirements": ["符合模板要求", "适应目标场景"],
                "success_criteria": "内容满足用户需求",
            }

        # Update state with analysis results
        state["user_intent"] = analysis.get("user_intent", "")
        state["target_audience"] = analysis.get("target_audience", "")
        state["key_messages"] = analysis.get("key_messages", [])
        state["tone_guidelines"] = analysis.get("tone_guidelines", [])
        state["requirements"] = analysis.get("content_requirements", [])

        # Update token usage
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            state["token_usage"]["prompt_tokens"] += (
                response.usage_metadata.get("prompt_tokens", 0)
            )
            state["token_usage"]["completion_tokens"] += (
                response.usage_metadata.get("completion_tokens", 0)
            )
            state["token_usage"]["total_tokens"] += response.usage_metadata.get(
                "total_tokens", 0
            )

        # Add analysis message to state
        state["messages"].append(response)

    except Exception as e:
        state["stage"] = WritingStage.ERROR
        state["error_message"] = f"Analysis failed: {str(e)}"
        # Set default values
        state["user_intent"] = "生成符合要求的内容"
        state["target_audience"] = state["context"].get("target_audience", "目标读者")
        state["key_messages"] = ["传达核心信息"]
        state["tone_guidelines"] = [f"使用{state['style']}风格"]
        state["requirements"] = ["符合场景要求"]

    return state
