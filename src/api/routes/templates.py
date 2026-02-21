"""Templates API routes."""
from fastapi import APIRouter, HTTPException, Path, status

from src.api.schemas.responses import TemplateInfo, TemplatesResponse
from src.core.prompts import list_templates
from src.templates.email import EMAIL_TEMPLATES
from src.templates.marketing import MARKETING_TEMPLATES
from src.templates.report import REPORT_TEMPLATES

router = APIRouter()

# Template registry
TEMPLATE_REGISTRY = {
    "marketing": MARKETING_TEMPLATES,
    "email": EMAIL_TEMPLATES,
    "report": REPORT_TEMPLATES,
}


@router.get("/templates/{scene}", response_model=TemplatesResponse)
async def get_templates(
    scene: str = Path(..., description="场景：marketing/email/report")
):
    """Get available templates for a scene.

    This endpoint returns all available templates
    for the specified scene (marketing, email, or report).
    """
    if scene not in TEMPLATE_REGISTRY:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene not found: {scene}. Available: {list(TEMPLATE_REGISTRY.keys())}",
        )

    templates = TEMPLATE_REGISTRY[scene]
    template_list = []

    for template_id, template in templates.items():
        template_list.append(
            TemplateInfo(
                id=template_id,
                name=template.name,
                description=template.description,
                variables=template.variables,
                example=getattr(template, "example", None),
            )
        )

    return TemplatesResponse(scene=scene, templates=template_list)


@router.get("/templates", response_model=dict)
async def get_all_templates():
    """Get all available templates across all scenes.

    This endpoint returns all templates organized by scene.
    """
    result = {}

    for scene, templates in TEMPLATE_REGISTRY.items():
        template_list = []
        for template_id, template in templates.items():
            template_list.append(
                {
                    "id": template_id,
                    "name": template.name,
                    "description": template.description,
                    "variables": template.variables,
                }
            )
        result[scene] = template_list

    return result


@router.get("/templates/{scene}/{template_id}", response_model=TemplateInfo)
async def get_template_detail(
    scene: str = Path(..., description="场景"),
    template_id: str = Path(..., description="模板ID"),
):
    """Get detailed information about a specific template.

    This endpoint returns complete details about a specific template
    including its structure, variables, and example.
    """
    if scene not in TEMPLATE_REGISTRY:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Scene not found: {scene}",
        )

    templates = TEMPLATE_REGISTRY[scene]

    if template_id not in templates:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template not found: {template_id}",
        )

    template = templates[template_id]

    return TemplateInfo(
        id=template_id,
        name=template.name,
        description=template.description,
        variables=template.variables,
        example=getattr(template, "example", None),
    )
