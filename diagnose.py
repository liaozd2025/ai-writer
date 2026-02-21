#!/usr/bin/env python3
"""诊断脚本 - 检查 API 配置和响应"""
import requests
import json

print("=" * 60)
print("AI Writer API 诊断工具")
print("=" * 60)

# 1. 检查服务健康状态
print("\n1. 检查服务状态...")
try:
    response = requests.get("http://localhost:8000/health", timeout=5)
    if response.status_code == 200:
        print(f"   ✅ 服务正常运行: {response.json()}")
    else:
        print(f"   ❌ 服务异常: HTTP {response.status_code}")
except Exception as e:
    print(f"   ❌ 无法连接到服务: {e}")
    print("   请确保服务已启动: uvicorn src.api.main:app --reload")
    exit(1)

# 2. 检查当前配置
print("\n2. 检查当前模型配置...")
from src.core.config import get_settings
from functools import lru_cache

get_settings.cache_clear()
settings = get_settings()

print(f"   默认提供商: {settings.default_model_provider.value}")
print(f"   默认模型: {settings.default_model_name}")
print(f"   API Key 已设置: {bool(settings.volcano_api_key)}")

# 3. 测试写作 API
print("\n3. 测试写作 API...")
print("   发送请求...")

try:
    response = requests.post(
        "http://localhost:8000/api/v1/write",
        json={
            "scene": "marketing",
            "template": "product_description",
            "context": {
                "product_name": "智能降噪耳机",
                "category": "消费电子",
                "key_benefits": "降噪、长续航",
                "target_audience": "年轻人",
                "price_range": "¥999"
            },
            "style": "enthusiastic",
            "version_count": 1
        },
        timeout=120
    )

    print(f"   响应状态码: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"\n   ✅ API 调用成功！")
        print(f"   请求 ID: {data.get('id')}")
        print(f"   使用模型: {data.get('model_used')}")
        print(f"   写作场景: {data.get('scene')}")
        print(f"   写作风格: {data.get('style')}")
        print(f"   Token 用量: {data.get('tokens_used')}")
        print(f"   处理时间: {data.get('processing_time')} 秒")
        print(f"   质量评分: {data.get('quality_score')}")

        content = data.get('content', '')
        if content:
            if content.startswith('[生成失败'):
                print(f"\n   ⚠️ 内容生成失败:")
                print(f"   {content}")
                print(f"\n   可能的原因:")
                print(f"   1. 模型名称不正确（火山引擎需要使用 Endpoint ID）")
                print(f"   2. API Key 无效")
                print(f"   3. 该模型需要单独开通权限")
            else:
                print(f"\n   ✅ 生成内容预览（前500字符）：")
                print(f"   {content[:500]}...")
        else:
            print(f"\n   ❌ 内容为空")
    else:
        print(f"\n   ❌ API 调用失败")
        try:
            error_data = response.json()
            print(f"   错误详情: {json.dumps(error_data, indent=2, ensure_ascii=False)}")
        except:
            print(f"   响应内容: {response.text[:1000]}")

except requests.exceptions.Timeout:
    print(f"   ❌ 请求超时（超过 120 秒）")
except Exception as e:
    print(f"   ❌ 请求异常: {e}")
    import traceback
    traceback.print_exc()

# 4. 提供解决方案
print("\n" + "=" * 60)
print("解决方案")
print("=" * 60)

print("""
1. 火山引擎（当前配置）
   问题: 模型名称需要使用 Endpoint ID 格式（ep-xxxxxxxxxxxxx）
   解决:
   - 登录 https://console.volcengine.com/ark/
   - 创建推理接入点（Endpoint）
   - 将 Endpoint ID 填入 .env 文件:
     DEFAULT_MODEL_NAME=ep-xxxxxxxxxxxxx

2. 切换到 OpenAI（需要有效 API Key）
   export OPENAI_API_KEY=sk-your-actual-api-key
   export DEFAULT_MODEL_PROVIDER=openai
   export DEFAULT_MODEL_NAME=gpt-3.5-turbo

3. 切换到阿里云通义千问
   export DASHSCOPE_API_KEY=your-actual-key
   export DEFAULT_MODEL_PROVIDER=qianwen
   export DEFAULT_MODEL_NAME=qwen-max
""")

print("=" * 60)
print("诊断完成")
print("=" * 60)
