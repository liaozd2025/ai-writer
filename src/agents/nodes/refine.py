"""Refinement node for the writing agent."""
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.state import WriterState, WritingStage
from src.core.models import ModelFactory


REFINEMENT_SYSTEM_PROMPT = """你是一位资深的内容编辑和润色专家。你的任务是优化和改进已有内容，使其更加精炼、有说服力和可读性。

润色原则：
1. 保持原意：不改变作者的核心观点和意图
2. 提升表达：让语言更流畅、更有力
3. 增强结构：优化段落和逻辑结构
4. 精炼语言：去除冗余，保留精华
5. 提升感染力：让内容更有说服力和吸引力

你需要从以下维度进行评估和改进：
- 清晰度：信息是否明确，逻辑是否清晰
- 简洁性：是否简洁有力，无冗余
- 说服力：是否有说服力，能否打动读者
- 可读性：是否易于阅读和理解
- 专业性：用词是否准确专业
- 连贯性：段落和句子之间是否流畅衔接

输出要求：
- 直接输出润色后的内容
- 可以简要说明主要改进点（在内容后）
- 保持原有的格式和结构类型"""

POLISH_SPECIFIC_PROMPT = """你是一位专业的内容编辑。请根据以下具体要求对内容进行润色。

原始内容：
{content}

润色要求：
{instruction}

风格偏好：
{style_preference}

请直接输出润色后的内容。如果要求无法实现，请说明原因并提供最佳替代方案。"""


def refine_node(state: WriterState) -> WriterState:
    """Refine and polish the generated content.

    This node:
    1. Evaluates the current draft quality
    2. Applies improvements for clarity, flow, and impact
    3. Ensures consistency with requirements

    Args:
        state: Current writer state

    Returns:
        Updated state with refined content
    """
    # Update state
    state["stage"] = WritingStage.REFINING
    state["current_step"] += 1

    # Skip refinement if no draft exists
    if not state.get("current_draft"):
        state["improvements"].append("No draft to refine")
        return state

    try:
        # Create model instance
        model = ModelFactory.create_model(
            provider=state.get("model_provider"),
            model_name=state.get("model_name"),
            temperature=0.4,  # Balanced for refinement
            max_tokens=4096,
        )

        # Build refinement prompt
        draft = state["current_draft"]

        refinement_prompt = f"""请对以下内容进行优化和润色：

【原始内容】
{draft}

【背景信息】
- 场景：{state['scene']}
- 模板：{state['template']}
- 风格：{state['style']}
- 目标受众：{state.get('target_audience', '一般读者')}

【核心信息】
{chr(10).join('- ' + msg for msg in state.get('key_messages', []))}

【润色重点】
1. 提升语言的流畅度和可读性
2. 增强说服力和感染力
3. 确保逻辑清晰，结构合理
4. 去除冗余，精炼表达
5. 保持原有的语气和风格

请直接输出润色后的内容，保持原有的格式和结构。不需要解释修改原因。"""

        # Create messages
        messages = [
            SystemMessage(content=REFINEMENT_SYSTEM_PROMPT),
            HumanMessage(content=refinement_prompt),
        ]

        # Refine content
        response = model.invoke(messages)
        refined_content = response.content

        # Update state
        state["current_draft"] = refined_content
        state["drafts"].append(refined_content)
        state["improvements"].extend([
            "提升语言流畅度",
            "增强表达力",
            "优化内容结构",
        ])
        state["polish_applied"].append("refinement_pass_1")

        # Update token usage
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            state["token_usage"]["prompt_tokens"] += response.usage_metadata.get("prompt_tokens", 0)
            state["token_usage"]["completion_tokens"] += response.usage_metadata.get("completion_tokens", 0)
            state["token_usage"]["total_tokens"] += response.usage_metadata.get("total_tokens", 0)

        # Add message to state
        state["messages"].append(response)

    except Exception as e:
        # Don't fail the whole workflow for refinement errors
        state["improvements"].append(f"Refinement skipped: {str(e)}")
        state["polish_applied"].append("refinement_skipped")

    return state


def polish_content(content: str, instruction: str, style: str = "formal", model_provider=None, model_name=None) -> str:
    """Polish content based on specific instructions.

    This is a standalone function for on-demand content polishing.

    Args:
        content: Content to polish
        instruction: Polishing instruction
        style: Target style
        model_provider: Model provider
        model_name: Model name

    Returns:
        Polished content
    """
    model = ModelFactory.create_model(
        provider=model_provider,
        model_name=model_name,
        temperature=0.5,
    )

    style_preference = {
        "formal": "正式、专业、规范",
        "casual": "轻松、自然、亲切",
        "humorous": "幽默、风趣、有趣",
        "professional": "专业、严谨、客观",
        "enthusiastic": "热情、激昂、有力",
        "minimal": "简洁、明了、直接",
    }.get(style, "根据内容自动选择")

    prompt = POLISH_SPECIFIC_PROMPT.format(
        content=content,
        instruction=instruction,
        style_preference=style_preference,
    )

    messages = [
        SystemMessage(content=REFINEMENT_SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ]

    response = model.invoke(messages)
    return response.content
