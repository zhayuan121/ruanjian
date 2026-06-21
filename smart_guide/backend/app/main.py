"""
灵境智游 - AI数字人智能导览系统
主应用入口
"""
import os
import sys
import time
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.config import BASE_DIR, STATIC_DIR, UPLOAD_DIR, SERVICE_CONFIG
from app.database import init_db, seed_default_data

# ==================== 日志配置 ====================
logging.basicConfig(
    level=getattr(logging, SERVICE_CONFIG["log_level"]),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(BASE_DIR / "app.log", encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


# ==================== 生命周期管理 ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("=" * 50)
    logger.info("  灵境智游 - AI数字人智能导览系统 启动中...")
    logger.info("=" * 50)

    # 初始化数据库
    init_db()
    seed_default_data()

    # 尝试自动导入景区资料
    try:
        from app.services.scenic_importer import scenic_importer
        files = scenic_importer.list_available_files()
        if files:
            logger.info(f"发现 {len(files)} 个景区资料文件，正在自动导入...")
            result = await scenic_importer.import_all_files()
            logger.info(f"景区资料导入完成: {result.get('imported', 0)} 成功, {result.get('failed', 0)} 失败")
    except Exception as e:
        logger.warning(f"景区资料自动导入失败（可手动导入）: {e}")

    logger.info("系统启动完成！")
    yield
    logger.info("系统正在关闭...")


# ==================== 创建应用 ====================
app = FastAPI(
    title="灵境智游 - AI数字人智能导览系统",
    description="基于多模态大模型的景区智能导览系统，支持数字人交互、知识库问答、个性化推荐",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)


# ==================== 中间件 ====================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 请求计时中间件
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """记录请求处理时间"""
    start_time = time.time()
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(round(process_time, 3))
        # 记录慢请求
        if process_time > 5:
            logger.warning(f"慢请求: {request.method} {request.url.path} 耗时 {process_time:.2f}s")
        return response
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(f"请求处理异常: {request.method} {request.url.path} 耗时 {process_time:.2f}s - {e}")
        return JSONResponse(
            status_code=500,
            content={"detail": "服务器内部错误", "message": str(e)}
        )


# ==================== 全局异常处理 ====================
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    logger.error(f"全局异常: {request.method} {request.url.path} - {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "服务器内部错误",
            "message": str(exc),
            "path": request.url.path
        }
    )


# ==================== 注册路由 ====================

# 健康检查
@app.get("/health", tags=["系统"])
async def health_check():
    """系统健康检查"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "service": "灵境智游 - AI数字人智能导览系统",
        "timestamp": time.time()
    }


# 系统信息
@app.get("/system/info", tags=["系统"])
async def system_info():
    """系统信息"""
    return {
        "name": "灵境智游",
        "version": "2.0.0",
        "description": "AI数字人智能导览系统",
        "python_version": sys.version,
        "api_docs": "/docs",
        "features": [
            "多模态交互（文本/语音）",
            "2D数字人驱动（表情/口型/动作）",
            "RAG知识库问答",
            "个性化路线推荐",
            "情感分析与游客洞察",
            "数据大屏概览",
            "数字人形象配置"
        ]
    }


# 注册API路由
from app.api import tourist, admin, knowledge, digital_human, voice, websocket

app.include_router(tourist.router, prefix="/api/tourist", tags=["游客端"])
app.include_router(admin.router, prefix="/api/admin", tags=["管理后台"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(digital_human.router, prefix="/api/digital-human", tags=["数字人"])
app.include_router(voice.router, prefix="/api/voice", tags=["语音服务"])
app.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])


# 静态文件服务
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# 外部静态文件目录（项目根目录下的 static/）
EXTERNAL_STATIC = BASE_DIR.parent / "static"
if EXTERNAL_STATIC.exists():
    app.mount("/external-static", StaticFiles(directory=str(EXTERNAL_STATIC)), name="external-static")



# ==================== 启动入口 ====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level=SERVICE_CONFIG["log_level"].lower()
    )
