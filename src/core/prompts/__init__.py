"""Prompt templates for different writing scenarios."""
from src.core.prompts.marketing import MARKETING_PROMPTS
from src.core.prompts.email import EMAIL_PROMPTS
from src.core.prompts.report import REPORT_PROMPTS

__all__ = ["MARKETING_PROMPTS", "EMAIL_PROMPTS", "REPORT_PROMPTS"]


SCENE_PROMPTS = {
    "marketing": MARKETING_PROMPTS,
    "email": EMAIL_PROMPTS,
    "report": REPORT_PROMPTS,
}


def get_prompt(scene: str, template: str) -> str:
    """Get a prompt template by scene and template name.

    Args:
        scene: The scene (marketing, email, report)
        template: The template name

    Returns:
        The prompt template string

    Raises:
        KeyError: If scene or template not found
    """
    scene_prompts = SCENE_PROMPTS.get(scene)
    if scene_prompts is None:
        raise KeyError(f"Scene not found: {scene}")

    prompt = scene_prompts.get(template)
    if prompt is None:
        raise KeyError(f"Template not found: {template} in scene {scene}")

    return prompt


def list_templates(scene: str | None = None) -> dict:
    """List available templates.

    Args:
        scene: Optional scene to filter by

    Returns:
        Dictionary of scenes and their templates
    """
    if scene:
        if scene in SCENE_PROMPTS:
            return {scene: list(SCENE_PROMPTS[scene].keys())}
        return {}

    return {scene: list(templates.keys()) for scene, templates in SCENE_PROMPTS.items()}
