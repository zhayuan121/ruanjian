"""Test API endpoints"""
import httpx
import json

BASE = "http://localhost:8000"

def test_endpoint(name, method="GET", path="/health", data=None):
    url = f"{BASE}{path}"
    try:
        if method == "GET":
            r = httpx.get(url, timeout=5)
        else:
            r = httpx.post(url, json=data, timeout=5)
        print(f"✅ {name}: {r.status_code}")
        if r.status_code < 400:
            resp = r.json()
            if isinstance(resp, dict):
                # Print summary
                keys = list(resp.keys())[:5]
                print(f"   Response keys: {keys}")
            print(f"   Response: {json.dumps(resp, ensure_ascii=False, indent=2)[:200]}")
        else:
            print(f"   Error: {r.text[:200]}")
        return r
    except Exception as e:
        print(f"❌ {name}: {e}")
        return None

# Test all endpoints
print("=" * 60)
print("测试灵境智游 API 端点")
print("=" * 60)

# System
test_endpoint("健康检查", "GET", "/health")
test_endpoint("系统信息", "GET", "/system/info")

# Tourist
test_endpoint("游客注册", "POST", "/api/tourist/register", {
    "device_id": "test-device-001",
    "nickname": "测试游客"
})

test_endpoint("景点列表", "GET", "/api/tourist/scenic-spots")

test_endpoint("智能对话", "POST", "/api/tourist/chat", {
    "message": "你好，请介绍一下景区",
    "session_id": "test-session-001"
})

# Admin
test_endpoint("管理员登录", "POST", "/api/admin/login", {
    "username": "admin",
    "password": "admin123"
})

# Knowledge
test_endpoint("知识库文档列表", "GET", "/api/knowledge/documents")

test_endpoint("知识库搜索", "POST", "/api/knowledge/search", {
    "query": "景区介绍",
    "top_k": 3
})

# Digital Human
test_endpoint("数字人配置", "GET", "/api/digital-human/config")
test_endpoint("数字人配置列表", "GET", "/api/digital-human/configs")

# Voice
test_endpoint("语音列表", "GET", "/api/voice/voices")
test_endpoint("TTS语音合成", "POST", "/api/voice/tts", {
    "text": "你好，欢迎来到景区"
})

print("\n" + "=" * 60)
print("测试完成!")
