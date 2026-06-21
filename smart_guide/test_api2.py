"""Quick API test - writes output to file"""
import httpx, json, sys

BASE = "http://localhost:8000"
results = []

def test(name, method="GET", path="/health", data=None):
    url = f"{BASE}{path}"
    try:
        if method == "GET":
            r = httpx.get(url, timeout=5)
        else:
            r = httpx.post(url, json=data, timeout=5)
        status = "✅" if r.status_code < 400 else "❌"
        resp = r.json() if r.status_code < 400 else r.text[:100]
        msg = f"{status} {name}: {r.status_code}"
        results.append(msg)
        if isinstance(resp, dict):
            results.append(f"   keys: {list(resp.keys())[:5]}")
    except Exception as e:
        results.append(f"❌ {name}: {e}")

test("健康检查", "GET", "/health")
test("系统信息", "GET", "/system/info")
test("游客注册", "POST", "/api/tourist/register", {"device_id": "test-device-001", "nickname": "测试游客"})
test("景点列表", "GET", "/api/tourist/scenic-spots")
test("智能对话", "POST", "/api/tourist/chat", {"message": "你好", "session_id": "test-session-001"})
test("管理员登录", "POST", "/api/admin/login", {"username": "admin", "password": "admin123"})
test("知识库文档列表", "GET", "/api/knowledge/documents")
test("知识库搜索", "POST", "/api/knowledge/search", {"query": "景区介绍", "top_k": 3})
test("数字人配置", "GET", "/api/digital-human/config")
test("数字人配置列表", "GET", "/api/digital-human/configs")
test("语音列表", "GET", "/api/voice/voices")
test("TTS语音合成", "POST", "/api/voice/tts", {"text": "你好"})

with open("test_result2.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(results))
print("Done - check test_result2.txt")
