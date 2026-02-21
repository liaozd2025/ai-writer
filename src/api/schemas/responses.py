"""Response schemas for API endpoints."""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    """Token usage information."""

    prompt_tokens: int = Field(default=0, description="提示词token数")
    completion_tokens: int = Field(default=0, description="生成内容token数")
    total_tokens: int = Field(default=0, description="总token数")


class WriteResponse(BaseModel):
    """Response schema for writing endpoint."""

    id: str = Field(..., description="生成任务ID")
    content: str = Field(..., description="生成的内容")
    versions: List[str] = Field(default_factory=list, description="多个版本（如生成多版本）")
    scene: str = Field(..., description="写作场景")
    template: str = Field(..., description="使用的模板")
    style: str = Field(..., description="写作风格")
    model_used: str = Field(..., description="使用的模型")
    tokens_used: TokenUsage = Field(..., description="Token使用情况")
    finish_reason: str = Field(default="completed", description="完成原因")
    processing_time: Optional[float] = Field(default=None, description="处理时间（秒）")
    quality_score: Optional[float] = Field(default=None, description="质量评分（1-10）")


class PolishResponse(BaseModel):
    """Response schema for polish endpoint."""

    id: str = Field(..., description="润色任务ID")
    original_content: str = Field(..., description="原始内容")
    polished_content: str = Field(..., description="润色后的内容")
    changes_made: List[str] = Field(default_factory=list, description="主要修改点")
    style_applied: str = Field(..., description="应用的风格")
    tokens_used: TokenUsage = Field(..., description="Token使用情况")
    processing_time: Optional[float] = Field(default=None, description="处理时间（秒）")


class StyleOption(BaseModel):
    """Style option schema."""

    id: str = Field(..., description="风格ID")
    name: str = Field(..., description="风格名称")
    description: str = Field(..., description="风格描述")
    example: Optional[str] = Field(default=None, description="示例文本")
    suitable_scenes: List[str] = Field(default_factory=list, description="适合的场景")


class StylesResponse(BaseModel):
    """Response schema for styles endpoint."""

    styles: List[StyleOption] = Field(..., description="可用风格列表")


class TemplateInfo(BaseModel):
    """Template information schema."""

    id: str = Field(..., description="模板ID")
    name: str = Field(..., description="模板名称")
    description: str = Field(..., description="模板描述")
    variables: List[str] = Field(default_factory=list, description="所需变量列表")
    example: Optional[str] = Field(default=None, description="示例输出")


class TemplatesResponse(BaseModel):
    """Response schema for templates endpoint."""

    scene: str = Field(..., description="场景")
    templates: List[TemplateInfo] = Field(..., description="模板列表")


class ModelInfo(BaseModel):
    """Model information schema."""

    id: str = Field(..., description="模型ID")
    name: str = Field(..., description="模型名称")
    provider: str = Field(..., description="提供商")
    description: str = Field(..., description="描述")
    max_tokens: int = Field(default=4096, description="最大token数")
    supports_streaming: bool = Field(default=True, description="是否支持流式")


class ModelsResponse(BaseModel):
    """Response schema for models endpoint."""

    models: List[ModelInfo] = Field(..., description="可用模型列表")
    default_model: str = Field(..., description="默认模型ID")


class ErrorResponse(BaseModel):
    """Error response schema."""

    error: str = Field(..., description="错误类型")
    message: str = Field(..., description="错误信息")
    details: Optional[Dict[str, Any]] = Field(default=None, description="详细错误信息")
    request_id: Optional[str] = Field(default=None, description="请求ID")


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="版本号")
    timestamp: str = Field(..., description="当前时间戳")
