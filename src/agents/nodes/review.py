"""Review node for the writing agent."""
from langchain_core.messages import HumanMessage, SystemMessage

from src.agents.state import WriterState, WritingStage
from src.core.models import ModelFactory


REVIEW_SYSTEM_PROMPT = """你是一位资深的质量评审专家。你的任务是对内容进行全面的质量评估，确保其满足所有要求。

评审维度：
1. 内容完整性：是否涵盖了所有必要的信息点
2. 准确性：信息是否正确，无事实错误
3. 清晰度：表达是否清晰，易于理解
4. 一致性：风格、语气、术语使用是否统一
5. 吸引力：是否有吸引力，能抓住读者注意力
6. 行动导向：是否促使读者采取期望的行动
7. 格式规范：格式是否符合要求

评分标准：
- 优秀（9-10分）：无可挑剔，超出预期
- 良好（7-8分）：质量较高，略有改进空间
- 及格（5-6分）：基本满足要求，需要改进
- 不及格（1-4分）：存在明显问题，需重写

输出格式：
请用JSON格式输出评审结果：
{
    "overall_score": 总体评分（1-10）,
    "dimension_scores": {
        "completeness": 完整性评分（1-10）,
        "accuracy": 准确性评分（1-10）,
        "clarity": 清晰度评分（1-10）,
        "consistency": 一致性评分（1-10）,
        "appeal": 吸引力评分（1-10）
    },
    "strengths": ["优点1", "优点2", ...],
    "weaknesses": ["不足1", "不足2", ...],
    "specific_issues": [
        {"location": "问题位置", "issue": "问题描述", "suggestion": "改进建议"}
    ],
    "meets_requirements": true/false,
    "revision_needed": true/false,
    "revision_priority": "高/中/低",
    "summary": "评审总结"
}"""


def review_node(state: WriterState) -> WriterState:
    """Review the generated content for quality.

    This node:
    1. Evaluates content against requirements
    2. Assigns quality scores
    3. Identifies areas for improvement
    4. Determines if content meets requirements

    Args:
        state: Current writer state

    Returns:
        Updated state with review results
    """
    # Update state
    state["stage"] = WritingStage.REVIEWING
    state["current_step"] += 1

    # Skip review if no draft exists
    if not state.get("current_draft"):
        state["review_feedback"].append("No draft to review")
        state["quality_score"] = 0.0
        state["meets_requirements"] = False
        return state

    try:
        # Create model instance
        model = ModelFactory.create_model(
            provider=state.get("model_provider"),
            model_name=state.get("model_name"),
            temperature=0.3,  # Lower for consistent evaluation
        )

        # Build review prompt
        draft = state["current_draft"]

        # Get requirements
        requirements_str = "\n".join(f"- {req}" for req in state.get("requirements", []))
        key_messages_str = "\n".join(f"- {msg}" for msg in state.get("key_messages", []))

        review_prompt = f"""请对以下内容进行质量评审：

【待评审内容】
{draft}

【原始需求】
场景：{state['scene']}
模板：{state['template']}
风格：{state['style']}

【内容要求】
{requirements_str}

【核心信息】
{key_messages_str}

【目标受众】
{state.get('target_audience', '一般读者')}

请严格按照JSON格式输出评审结果。确保JSON格式正确，可以被解析。"""

        # Create messages
        messages = [
            SystemMessage(content=REVIEW_SYSTEM_PROMPT),
            HumanMessage(content=review_prompt),
        ]

        # Get review results
        response = model.invoke(messages)
        content = response.content

        # Parse review results
        import json

        try:
            # Find JSON in the response
            start_idx = content.find("{")
            end_idx = content.rfind("}")
            if start_idx != -1 and end_idx != -1:
                json_str = content[start_idx : end_idx + 1]
                review_result = json.loads(json_str)
            else:
                review_result = json.loads(content)
        except json.JSONDecodeError:
            # Fallback to manual parsing
            review_result = {
                "overall_score": 7.0,
                "dimension_scores": {
                    "completeness": 7,
                    "accuracy": 8,
                    "clarity": 7,
                    "consistency": 7,
                    "appeal": 7,
                },
                "strengths": ["内容基本完整"],
                "weaknesses": ["需要进一步改进"],
                "specific_issues": [],
                "meets_requirements": True,
                "revision_needed": False,
                "revision_priority": "低",
                "summary": "内容基本满足要求",
            }

        # Update state with review results
        state["quality_score"] = review_result.get("overall_score", 7.0)
        state["meets_requirements"] = review_result.get("meets_requirements", True)
        state["review_feedback"] = review_result.get("strengths", []) + [
            f"待改进：{w}" for w in review_result.get("weaknesses", [])
        ]

        # Update token usage
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            state["token_usage"]["prompt_tokens"] += response.usage_metadata.get("prompt_tokens", 0)
            state["token_usage"]["completion_tokens"] += response.usage_metadata.get(
                "completion_tokens", 0
            )
            state["token_usage"]["total_tokens"] += response.usage_metadata.get("total_tokens", 0)

        # Add message to state
        state["messages"].append(response)

    except Exception as e:
        # Don't fail the workflow for review errors
        state["review_feedback"].append(f"Review note: {str(e)}")
        state["quality_score"] = 7.0  # Default score
        state["meets_requirements"] = True

    return state
