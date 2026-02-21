"""Styles API routes."""
from fastapi import APIRouter

from src.api.schemas.responses import StyleOption, StylesResponse

router = APIRouter()

# Style definitions
STYLES = {
    "formal": StyleOption(
        id="formal",
        name="正式",
        description="正式专业：使用规范的书面语，避免口语化表达，适合商务场景",
        example="尊敬的客户，感谢您对我们产品的关注。我们将竭诚为您提供优质服务。",
        suitable_scenes=["email", "report"],
    ),
    "casual": StyleOption(
        id="casual",
        name="轻松",
        description="轻松自然：使用日常用语，语气亲切友好，适合社交媒体",
        example="嘿，朋友！来看看这个超棒的产品，我相信你会喜欢的！",
        suitable_scenes=["marketing"],
    ),
    "humorous": StyleOption(
        id="humorous",
        name="幽默",
        description="幽默风趣：适当使用幽默元素，让读者会心一笑",
        example="还在为选择困扰吗？别担心，我们这款产品不会让你'选择困难症'发作的！",
        suitable_scenes=["marketing"],
    ),
    "professional": StyleOption(
        id="professional",
        name="专业",
        description="专业严谨：使用行业术语，逻辑清晰，适合学术/技术文档",
        example="根据市场调研数据，本产品具有显著的竞争优势。以下从三个维度进行分析...",
        suitable_scenes=["report"],
    ),
    "enthusiastic": StyleOption(
        id="enthusiastic",
        name="热情",
        description="热情激昂：充满激情，用词有力，激发读者兴趣",
        example="这是一个改变游戏规则的机会！让我们一起创造非凡！",
        suitable_scenes=["marketing"],
    ),
    "minimal": StyleOption(
        id="minimal",
        name="极简",
        description="极简风格：简洁明了，去除冗余，直击要点",
        example="产品特点：\n1. 高效\n2. 稳定\n3. 易用",
        suitable_scenes=["email", "report"],
    ),
}


@router.get("/styles", response_model=StylesResponse)
async def get_styles():
    """Get available writing styles.

    This endpoint returns all available writing styles
    with their descriptions and use cases.
    """
    return StylesResponse(styles=list(STYLES.values()))


@router.get("/styles/{style_id}", response_model=StyleOption)
async def get_style(style_id: str):
    """Get details of a specific style.

    Args:
        style_id: Style identifier

    Returns:
        Style details
    """
    if style_id not in STYLES:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Style not found: {style_id}")
    return STYLES[style_id]
