"""
启动脚本
"""
import uvicorn
import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


if __name__ == "__main__":
    print("=" * 50)
    print("  灵境智游 - AI数字人智能导览系统")
    print("  Smart Guide System v1.0.0")
    print("=" * 50)
    print()
    print("  启动后端服务...")
    print("  API文档: http://localhost:8000/docs")
    print("  健康检查: http://localhost:8000/health")
    print()

    # 启动服务
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
