"""
系统配置 - 集中管理所有配置项
"""
import os
from pathlib import Path

# 加载 .env 文件
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).resolve().parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
except ImportError:
    pass

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# ==================== 数据库配置 ====================
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR}/smart_guide.db")

# ==================== JWT配置 ====================
JWT_SECRET = os.getenv("JWT_SECRET", "smart-guide-secret-key-2024-v2")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION = 86400  # Token过期时间：24小时

# ==================== AI模型配置 ====================
# 支持 DeepSeek、通义千问等兼容 OpenAI API 格式的大模型
# DeepSeek: https://platform.deepseek.com/ 获取 API Key
AI_CONFIG = {
    "deepseek": {
        "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat"
    },
    "qwen": {
        "api_key": os.getenv("QWEN_API_KEY", ""),
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-turbo"
    },
    "local": {
        "model_path": os.getenv("LOCAL_MODEL_PATH", ""),
        "enabled": False
    }
}

# ==================== 知识库配置 ====================
KNOWLEDGE_CONFIG = {
    "chunk_size": 500,
    "chunk_overlap": 50,
    "embedding_model": "paraphrase-multilingual-MiniLM-L12-v2",
    "top_k": 5,
    "cache_ttl": 60
}

# ==================== 语音配置 ====================
VOICE_CONFIG = {
    "enabled": True,
    "max_duration": 10,
    "sample_rate": 16000,
    "language": "zh-CN"
}

# ==================== 服务配置 ====================
SERVICE_CONFIG = {
    "api_timeout": 15.0,  # API超时时间（秒），DeepSeek响应较慢
    "max_history": 10,    # 最大对话历史轮数
    "rate_limit": 30,     # 每分钟最大请求数
    "log_level": "INFO"
}

# ==================== 静态文件配置 ====================
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
