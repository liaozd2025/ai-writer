"""Request schemas for API endpoints."""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class StyleConfig(BaseModel):
    """Writing style configuration."""

    tone: str = Field(default="formal", description="语气风格")
    formality: str = Field(default="professional", description="正式程度")
    creativity: float = Field(
        default=0.7, ge=0.0, le=1.0, description="创意程度（0-1）"
    )


class WriteRequest(BaseModel):
    """Request schema for writing endpoint."""

    scene: str = Field(
        ..., description="写作场景：marketing(营销), email(邮件), report(报告)"
    )
    template: str = Field(..., description="模板名称")
    context: Dict[str, Any] = Field(default_factory=dict, description="模板上下文变量")
    style: str = Field(default="formal", description="写作风格：formal/casual/humorous/professional/enthusiastic/minimal")
    model: Optional[str] = Field(default=None, description="指定模型（格式：provider/model_name）")
    stream: bool = Field(default=False, description="是否流式输出")
    version_count: int = Field(default=1, ge=1, le=3, description="生成版本数量（1-3）")

    @field_validator("scene")
    @classmethod
    def validate_scene(cls, v: str) -> str:
        allowed = {"marketing", "email", "report"}
        if v not in allowed:
            raise ValueError(f"scene must be one of {allowed}")
        return v

    @field_validator("style")
    @classmethod
    def validate_style(cls, v: str) -> str:
        allowed = {"formal", "casual", "humorous", "professional", "enthusiastic", "minimal"}
        if v not in allowed:
            raise ValueError(f"style must be one of {allowed}")
        return v


class PolishRequest(BaseModel):
    """Request schema for polish endpoint."""

    content: str = Field(..., min_length=1, description="需要润色的内容")
    instruction: str = Field(..., min_length=1, description="润色要求/指令")
    style: Optional[str] = Field(default="formal", description="目标风格")
    tone: Optional[str] = Field(default=None, description="语气调整")
    model: Optional[str] = Field(default=None, description="指定模型")
    preserve_format: bool = Field(default=True, description="是否保留原有格式")


class ContinueRequest(BaseModel):
    """Request schema for continue writing endpoint."""

    content: str = Field(..., min_length=1, description="已写好的开头内容")
    context: Optional[Dict[str, Any]] = Field(default=None, description="额外上下文")
    target_length: Optional[int] = Field(default=None, description="目标字数")
    style: Optional[str] = Field(default="formal", description="写作风格")
    model: Optional[str] = Field(default=None, description="指定模型")


class MultiVersionRequest(BaseModel):
    """Request schema for multi-version generation."""

    scene: str = Field(..., description="写作场景")
    template: str = Field(..., description="模板名称")
    context: Dict[str, Any] = Field(default_factory=dict, description="上下文变量")
    style: str = Field(default="formal", description="写作风格")
    version_count: int = Field(default=3, ge=2, le=5, description="版本数量（2-5）")
    variation_focus: Optional[List[str]] = Field(
        default=None, description="各版本的侧重点"
    )
    model: Optional[str] = Field(default=None, description="指定模型")
