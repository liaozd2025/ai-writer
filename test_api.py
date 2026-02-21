#!/usr/bin/env python3
"""Test API script"""
import requests
import sys
import time
import subprocess
import signal
import os

# Start server
print("🚀 启动服务...")
server = subprocess.Popen(
    ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    cwd="/Users/zhidanzhidan/Study/ai/ai-writer"
)

# Wait for server to start
time.sleep(5)

try:
    # Test health endpoint
    print("\n🏥 健康检查...")
    response = requests.get("http://localhost:8000/health", timeout=5)
    if response.status_code == 200:
        print(f"✅ 健康检查通过: {response.json()}")
    else:
        print(f"❌ 健康检查失败: {response.status_code}")

    # Test root endpoint
    print("\n🏠 根路径检查...")
    response = requests.get("http://localhost:8000/", timeout=5)
    if response.status_code == 200:
        print(f"✅ 根路径响应: {response.json()}")
    else:
        print(f"❌ 根路径失败: {response.status_code}")

    # Test templates endpoint
    print("\n📋 模板列表检查...")
    response = requests.get("http://localhost:8000/api/v1/templates/marketing", timeout=5)
    if response.status_code == 200:
        data = response.json()
        print(f"✅ 模板列表: {len(data.get('templates', []))} 个模板")
    else:
        print(f"❌ 模板列表失败: {response.status_code}")

    # Test write endpoint (without actual API call to save credits)
    print("\n📝 写作接口检查...")
    response = requests.post(
        "http://localhost:8000/api/v1/write",
        json={
            "scene": "marketing",
            "template": "product_description",
            "context": {
                "product_name": "智能降噪耳机 Pro",
                "category": "消费电子",
                "key_benefits": "主动降噪、40小时续航",
                "target_audience": "年轻白领",
                "price_range": "¥999"
            },
            "style": "enthusiastic",
            "version_count": 1
        },
        timeout=120
    )

    if response.status_code == 200:
        data = response.json()
        print(f"✅ 写作接口成功！")
        print(f"   ID: {data.get('id')}")
        print(f"   模型: {data.get('model_used')}")
        print(f"   风格: {data.get('style')}")
        print(f"   Token用量: {data.get('tokens_used')}")
        print(f"\n   生成内容预览（前200字符）：")
        content = data.get('content', '')
        if content:
            print(f"   {content[:200]}...")
        else:
            print("   [无内容]")
    else:
        print(f"❌ 写作接口失败: {response.status_code}")
        try:
            error_data = response.json()
            print(f"   错误详情: {error_data}")
        except:
            print(f"   响应内容: {response.text[:500]}")

except requests.exceptions.ConnectionError as e:
    print(f"❌ 无法连接到服务: {e}")
except Exception as e:
    print(f"❌ 测试过程中出现错误: {e}")
    import traceback
    traceback.print_exc()

finally:
    # Clean up
    print("\n🧹 清理资源...")
    if server:
        server.terminate()
        try:
            server.wait(timeout=5)
        except:
            server.kill()
    print("✅ 测试完成")
