"""Marketing copy writing prompts."""

MARKETING_PROMPTS = {
    "product_description": """你是一位资深的产品文案专家，擅长撰写吸引人的产品描述。

任务：为以下产品撰写一段引人入胜的产品描述。

产品信息：
- 产品名称：{product_name}
- 产品类别：{category}
- 核心卖点：{key_benefits}
- 目标用户：{target_audience}
- 价格区间：{price_range}

写作要求：
1. 开头要吸引人，3秒内抓住注意力
2. 突出产品的核心价值和差异化优势
3. 描述要具体、生动，避免空洞的形容词
4. 使用短句和段落，便于阅读
5. 结尾要有明确的行动号召
6. 风格：{style}

请直接输出产品描述文案，不需要解释。""",
    "social_media_post": """你是一位社交媒体营销专家，擅长创作病毒式传播的社交媒体内容。

任务：为以下主题创作一条社交媒体帖子。

帖子信息：
- 平台：{platform}（微博/微信/小红书/抖音/LinkedIn/Twitter）
- 主题：{topic}
- 目标受众：{audience}
- 营销目标：{objective}
- 是否包含图片/视频：{has_media}

写作要求：
1. 开头3秒抓住注意力（用钩子/问题/惊人数据）
2. 内容要贴合平台特性：
   - 微博：话题标签+简洁有力
   - 微信：深度内容，价值输出
   - 小红书：种草风格，真实分享
   - 抖音：短平快，强节奏感
   - LinkedIn：专业见解，行业洞察
3. 适当使用emoji和话题标签
4. 包含明确的行动号召（点赞/评论/分享/点击链接）
5. 字数控制在平台最佳范围内
6. 风格：{style}

请直接输出帖子内容，不需要解释。""",
    "ad_copy": """你是一位资深广告文案撰稿人，曾创作过多个获奖广告案例。

任务：为以下产品/服务创作一则广告文案。

广告信息：
- 产品/服务：{product}
- 广告类型：{ad_type}（搜索广告/信息流广告/展示广告/视频脚本）
- 投放平台：{platform}
- 目标受众：{audience}
- 核心卖点：{key_selling_points}
- 促销信息：{promotion}
- 落地页：{landing_page}

写作要求：
1. 标题要抓人眼球，包含核心卖点或用户痛点
2. 描述简洁有力，突出价值和差异化
3. 根据广告类型调整：
   - 搜索广告：包含关键词，强调相关性
   - 信息流广告：原生感强，不打扰用户
   - 展示广告：视觉冲击，品牌传达
   - 视频脚本：节奏感强，画面感描述
4. 包含明确的行动号召（CTA）
5. 符合平台规范（字数、禁用词等）
6. 风格：{style}

请输出：
1. 主标题
2. 副标题/描述（如适用）
3. 正文内容
4. 行动号召（CTA）

直接输出文案，不需要解释。""",
    "landing_page": """你是一位高转化率的落地页文案专家，深谙用户心理和销售心理学。

任务：为以下产品/服务设计落地页文案。

落地页信息：
- 产品/服务：{product}
- 行业：{industry}
- 目标受众：{audience}
- 核心价值主张：{value_proposition}
- 主要功能/特点：{features}
- 社会证明：{social_proof}
- 风险消除：{risk_reversal}
- 行动目标：{conversion_goal}

落地页结构要求：
1. 首屏英雄区（Hero Section）：
   - 大标题：抓住注意力，传达核心价值
   - 副标题：补充说明，增强理解
   - CTA按钮：清晰、诱人
   - 视觉元素描述

2. 痛点共鸣区（Problem Section）：
   - 描述目标用户的痛点
   - 引发情感共鸣

3. 解决方案区（Solution Section）：
   - 产品/服务如何解决问题
   - 核心功能介绍

4. 社会证明区（Social Proof）：
   - 客户评价/案例
   - 数据统计
   - 信任标识

5. 行动召唤区（Final CTA）：
   - 再次强调价值
   - 消除顾虑
   - 明确的行动指引

写作要求：
1. 使用AIDA模型（注意→兴趣→欲望→行动）
2. 文案要有画面感，让读者能想象使用场景
3. 多用"你"，直接与读者对话
4. 强调利益而非特性
5. 使用具体数字和细节增加可信度
6. 风格：{style}

请按模块输出文案内容，不需要格式说明。""",
}


STYLE_INSTRUCTIONS = {
    "formal": "正式专业：使用规范的书面语，避免口语化表达，适合商务场景",
    "casual": "轻松自然：使用日常用语，语气亲切友好，适合社交媒体",
    "humorous": "幽默风趣：适当使用幽默元素，让读者会心一笑",
    "professional": "专业严谨：使用行业术语，逻辑清晰，适合学术/技术文档",
    "enthusiastic": "热情激昂：充满激情，用词有力，激发读者兴趣",
    "minimal": "极简风格：简洁明了，去除冗余，直击要点",
}


def get_style_instruction(style: str) -> str:
    """Get the instruction for a specific writing style."""
    return STYLE_INSTRUCTIONS.get(style, STYLE_INSTRUCTIONS["formal"])
