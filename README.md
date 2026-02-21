# AI Writer - 企业级AI写作助手

基于 LangGraph 开发的企业级AI写作助手API，支持营销文案、商务邮件、报告生成三大场景，可动态切换底层AI模型。

## 核心功能

1. **智能续写** - 根据开头自动续写内容
2. **内容润色** - 优化表达方式
3. **多版本生成** - 一次性生成多个备选方案
4. **风格切换** - 正式/轻松/幽默等不同语气

## 技术架构

### 技术栈

- **智能体框架**: LangGraph (状态机驱动的多步骤写作流程)
- **API框架**: FastAPI (异步高性能API)
- **配置管理**: Pydantic Settings (类型安全的配置)
- **模型支持**:
  - OpenAI (GPT-4, GPT-3.5)
  - Anthropic (Claude)
  - 阿里云 (通义千问)
  - 百度 (文心一言)
  - 本地模型 (Ollama)

### LangGraph 智能体设计

```
                    ┌─────────────────┐
                    │   开始 (START)   │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   需求分析节点    │  ◄── 解析用户意图、场景、风格
                    │  (analyze_node)  │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │   内容生成节点    │  ◄── 调用LLM生成初稿
                    │ (generate_node)  │
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
              │                             │
              ▼                             ▼
    ┌─────────────────┐         ┌─────────────────┐
    │   质量检查节点    │         │   内容优化节点    │
    │  (review_node)   │         │  (refine_node)   │
    └────────┬────────┘         └────────┬────────┘
             │                         │
             │    ┌─────────────────┐  │
             └───►│   结束 (END)    │◄─┘
                  └─────────────────┘
```

## 快速开始

### 安装

```bash
# 克隆项目
git clone <repository-url>
cd ai-writer

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -e ".[dev]"
```

### 配置

```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，配置您的API密钥
# OPENAI_API_KEY=your_openai_api_key
# ANTHROPIC_API_KEY=your_anthropic_api_key
# DASHSCOPE_API_KEY=your_dashscope_api_key
```

### 运行

```bash
# 开发模式
python -m src.api.main

# 或使用 uvicorn
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## API 使用示例

### 1. 写作接口

```bash
curl -X POST "http://localhost:8000/api/v1/write" \
  -H "Content-Type: application/json" \
  -d '{
    "scene": "marketing",
    "template": "product_description",
    "context": {
      "product_name": "智能降噪耳机 Pro",
      "category": "消费电子",
      "key_benefits": "主动降噪、40小时续航、Hi-Res音质",
      "target_audience": "通勤族、音乐爱好者",
      "price_range": "¥1,299-1,599"
    },
    "style": "enthusiastic",
    "model": "openai/gpt-4",
    "version_count": 2
  }'
```

### 2. 润色接口

```bash
curl -X POST "http://localhost:8000/api/v1/polish" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "这个产品很好，大家都喜欢。它有很多功能，用着很方便。",
    "instruction": "让表达更专业、更有说服力，适合商务场景",
    "style": "formal"
  }'
```

### 3. 获取模板列表

```bash
curl "http://localhost:8000/api/v1/templates/marketing"
```

### 4. 获取风格列表

```bash
curl "http://localhost:8000/api/v1/styles"
```

## 项目结构

```
ai-writer/
├── src/
│   ├── agents/              # LangGraph 智能体定义
│   │   ├── __init__.py
│   │   ├── writer_agent.py  # 主写作智能体
│   │   ├── nodes/           # 智能体节点
│   │   │   ├── __init__.py
│   │   │   ├── analyze.py   # 需求分析节点
│   │   │   ├── generate.py  # 内容生成节点
│   │   │   ├── refine.py    # 内容优化节点
│   │   │   └── review.py    # 质量检查节点
│   │   └── state.py         # 智能体状态定义
│   ├── api/                 # FastAPI 接口层
│   │   ├── __init__.py
│   │   ├── main.py          # 应用入口
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── write.py     # 写作接口
│   │   │   ├── polish.py    # 润色接口
│   │   │   └── styles.py    # 风格配置接口
│   │   └── schemas/
│   │       ├── __init__.py
│   │       ├── requests.py  # 请求模型
│   │       └── responses.py # 响应模型
│   ├── core/                # 核心配置与工具
│   │   ├── __init__.py
│   │   ├── config.py        # 配置管理（Pydantic Settings）
│   │   ├── models.py        # 多模型动态配置
│   │   ├── prompts/         # 提示词模板
│   │   │   ├── __init__.py
│   │   │   ├── marketing.py # 营销文案提示词
│   │   │   ├── email.py     # 商务邮件提示词
│   │   │   └── report.py    # 报告生成提示词
│   │   └── utils.py         # 工具函数
│   └── templates/           # 场景模板
│       ├── __init__.py
│       ├── marketing.py     # 营销文案模板
│       ├── email.py         # 商务邮件模板
│       └── report.py        # 报告模板
├── tests/                   # 测试目录
│   ├── __init__.py
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_config.py
│   │   └── test_utils.py
│   ├── integration/
│   │   ├── __init__.py
│   │   └── test_api.py
│   └── conftest.py
├── .env.example             # 环境变量示例
├── .gitignore
├── pyproject.toml           # Python 项目配置
└── README.md                # 项目文档
```

## 测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/

# 运行集成测试
pytest tests/integration/

# 带覆盖率报告
pytest --cov=src --cov-report=html
```

## 贡献

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 许可证

[MIT](LICENSE)

## 联系我们

- 项目主页：https://github.com/your-org/ai-writer
- 问题反馈：https://github.com/your-org/ai-writer/issues
- 邮箱：contact@ai-writer.com

---

Made with ❤️ by the AI Writer Team
