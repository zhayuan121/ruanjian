"""
数据库模型定义 - SQLAlchemy ORM
"""
import os
import json
import logging
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from app.config import DATABASE_URL, BASE_DIR

logger = logging.getLogger(__name__)

# 数据库引擎
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ==================== 数据库模型 ====================

class AdminUser(Base):
    """管理员用户"""
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    role = Column(String(20), default="admin")  # admin, super_admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Tourist(Base):
    """游客"""
    __tablename__ = "tourists"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(100), unique=True, index=True)
    nickname = Column(String(50), default="游客")
    interests = Column(JSON, default=list)  # 兴趣标签
    location = Column(String(200), nullable=True)  # GPS位置
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Conversation(Base):
    """对话记录"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    tourist_id = Column(Integer, ForeignKey("tourists.id"), nullable=True)
    session_id = Column(String(100), index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    emotion = Column(String(20), default="neutral")
    context_used = Column(Text, nullable=True)  # 使用的知识库上下文
    latency_ms = Column(Integer, default=0)  # 响应延迟(毫秒)
    is_feedback = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Feedback(Base):
    """用户反馈"""
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    tourist_id = Column(Integer, ForeignKey("tourists.id"), nullable=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=True)
    rating = Column(Integer, default=5)  # 1-5星
    content = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class ServiceLog(Base):
    """服务日志"""
    __tablename__ = "service_logs"

    id = Column(Integer, primary_key=True, index=True)
    service_type = Column(String(50), nullable=False)  # chat, voice, recommend, etc.
    duration_ms = Column(Integer, default=0)
    is_success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class KnowledgeDocument(Base):
    """知识库文档"""
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50), default="general")
    tags = Column(JSON, default=list)
    source = Column(String(200), default="")
    file_type = Column(String(20), default="text")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class KnowledgeChunk(Base):
    """知识库文本块"""
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("knowledge_documents.id"), nullable=False)
    content = Column(Text, nullable=False)
    chunk_index = Column(Integer, default=0)
    embedding = Column(Text, nullable=True)  # JSON格式的向量
    created_at = Column(DateTime, default=datetime.utcnow)


class DigitalHumanConfig(Base):
    """数字人配置"""
    __tablename__ = "digital_human_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), default="默认导游")
    model_type = Column(String(20), default="canvas2d")
    avatar_url = Column(String(500), default="")
    voice_type = Column(String(20), default="xiaoyun")
    costume = Column(String(20), default="modern")
    greeting = Column(Text, default="您好！欢迎来到景区，我是您的智能导游，很高兴为您服务！")
    personality = Column(String(200), default="热情、专业、耐心")
    hair_style = Column(String(20), default="long")
    hair_color = Column(String(20), default="#4a3728")
    eye_color = Column(String(20), default="#333333")
    skin_tone = Column(String(20), default="#ffe0bd")
    costume_color = Column(String(20), default="#5a6fd6")
    accessory = Column(String(20), default="none")
    background_style = Column(String(20), default="gradient")
    voice_speed = Column(String(10), default="1.0")
    voice_pitch = Column(String(10), default="1.1")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ScenicSpot(Base):
    """景区景点"""
    __tablename__ = "scenic_spots"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), default="general")  # 景点类型
    opening_hours = Column(String(100), default="8:00-18:00")
    address = Column(String(200), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    image_url = Column(String(500), nullable=True)
    tags = Column(JSON, default=list)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ==================== 数据库初始化 ====================

def init_db():
    """初始化数据库 - 创建所有表"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


def get_db():
    """获取数据库会话（FastAPI依赖注入）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_default_data():
    """填充默认数据"""
    db = SessionLocal()
    try:
        # 检查是否已有管理员
        admin = db.query(AdminUser).filter(AdminUser.username == "admin").first()
        if not admin:
            from app.auth import hash_password
            admin = AdminUser(
                username="admin",
                password_hash=hash_password("admin123"),
                role="super_admin"
            )
            db.add(admin)
            db.commit()
            logger.info("已创建默认管理员: admin/admin123")

        # 检查是否已有数字人配置
        config = db.query(DigitalHumanConfig).first()
        if not config:
            config = DigitalHumanConfig(
                name="小灵",
                personality="热情、专业、耐心",
                greeting="您好！欢迎来到景区，我是您的智能导游小灵，很高兴为您服务！"
            )
            db.add(config)
            db.commit()
            logger.info("已创建默认数字人配置")

    except Exception as e:
        db.rollback()
        logger.error(f"填充默认数据失败: {e}")
    finally:
        db.close()
