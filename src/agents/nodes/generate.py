"""Generation node for the writing agent."""
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.state import WriterState, WritingStage
from src.core.models import ModelFactory
from src.core.prompts import get_prompt
from src.core.prompts.marketing import get_style_instruction


GENERATION_SYSTEM_PROMPT = """你是一位专业的内容创作专家。你的任务是根据用户需求和分析结果，创作高质量的内容。

创作原则：
1. 以读者为中心，理解他们的需求和痛点
2. 内容要有价值，解决实际问题
3. 结构清晰，逻辑严密
4. 语言准确、生动、有感染力
5. 遵循指定的语气和风格要求

输出要求：
- 直接输出内容，不要添加解释性文字
- 确保内容完整，符合格式要求
- 使用恰当的段落和标点
- 适当使用格式增强可读性（如加粗、列表等）"""


def build_generation_prompt(state: WriterState) -> str:
    """Build the generation prompt from state.

    Args:
        state: Current writer state

    Returns:
        Complete prompt string
    """
    # Get the base prompt template
    try:
        base_prompt = get_prompt(state["scene"].value, state["template"])
    except KeyError:
        # Fallback to a generic prompt
        base_prompt = "请根据以下要求创作内容：{requirements}"

    # Get style instruction
    style_instruction = get_style_instruction(state["style"].value)

    # Build context string
    context_parts = []
    for key, value in state["context"].items():
        context_parts.append(f"{key}: {value}")
    context_str = "\n".join(context_parts)

    # Build analysis insights
    analysis_parts = []
    if state.get("user_intent"):
        analysis_parts.append(f"用户意图：{state['user_intent']}")
    if state.get("target_audience"):
        analysis_parts.append(f"目标受众：{state['target_audience']}")
    if state.get("key_messages"):
        analysis_parts.append(f"核心信息：{', '.join(state['key_messages'])}")
    analysis_str = "\n".join(analysis_parts)

    # Build the complete prompt
    full_prompt = f"""{base_prompt}

---

【上下文信息】
{context_str}

【风格要求】
{style_instruction}

【分析洞察】
{analysis_str}

【写作指导】
语气语调要求：
{chr(10).join(state.get('tone_guidelines', ['根据场景选择合适的语气']))}

内容要求：
{chr(10).join(state.get('requirements', ['满足场景需求']))}

请直接创作内容，确保：
1. 内容完整，符合所有要求
2. 语言流畅，有感染力
3. 结构清晰，易于阅读
4. 符合指定的语气和风格"""

    return full_prompt


def generate_node(state: WriterState) -> WriterState:
    """Generate content based on analysis.

    This node:
    1. Builds the generation prompt from state
    2. Calls the LLM to generate content
    3. Updates state with generated drafts

    Args:
        state: Current writer state

    Returns:
        Updated state with generated content
    """
    # Update state
    state["stage"] = WritingStage.GENERATING
    state["current_step"] += 1

    try:
        # Create model instance
        model = ModelFactory.create_model(
            provider=state.get("model_provider"),
            model_name=state.get("model_name"),
            temperature=0.7,  # Creative but controlled
            max_tokens=4096,
        )

        # Build generation prompt
        generation_prompt = build_generation_prompt(state)

        # Create messages
        messages = [
            SystemMessage(content=GENERATION_SYSTEM_PROMPT),
            HumanMessage(content=generation_prompt),
        ]

        # Generate content
        response = model.invoke(messages)
        content = response.content

        # Store the generated content
        state["drafts"].append(content)
        state["current_draft"] = content

        # Generate alternative versions if requested
        version_count = state.get("version_count", 1)
        if version_count > 1 and len(state["drafts"]) < version_count:
            # Generate variations with slightly different temperature
            for i in range(version_count - 1):
                variation_model = ModelFactory.create_model(
                    provider=state.get("model_provider"),
                    model_name=state.get("model_name"),
                    temperature=0.8 + (i * 0.1),  # Vary temperature
                    max_tokens=4096,
                )

                variation_prompt = generation_prompt + f"\n\n【变体要求】\n请创作一个不同角度或不同风格的版本（变体{i+2}），与之前版本有明显差异。"

                variation_messages = [
                    SystemMessage(content=GENERATION_SYSTEM_PROMPT),
                    HumanMessage(content=variation_prompt),
                ]

                variation_response = variation_model.invoke(variation_messages)
                state["drafts"].append(variation_response.content)

                # Update token usage
                if hasattr(variation_response, "usage_metadata") and variation_response.usage_metadata:
                    state["token_usage"]["prompt_tokens"] += variation_response.usage_metadata.get("prompt_tokens", 0)
                    state["token_usage"]["completion_tokens"] += variation_response.usage_metadata.get("completion_tokens", 0)
                    state["token_usage"]["total_tokens"] += variation_response.usage_metadata.get("total_tokens", 0)

        # Update token usage
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            state["token_usage"]["prompt_tokens"] += response.usage_metadata.get("prompt_tokens", 0)
            state["token_usage"]["completion_tokens"] += response.usage_metadata.get("completion_tokens", 0)
            state["token_usage"]["total_tokens"] += response.usage_metadata.get("total_tokens", 0)

        # Add message to state
        state["messages"].append(response)

    except Exception as e:
        state["stage"] = WritingStage.ERROR
        state["error_message"] = f"Generation failed: {str(e)}"

    return state
