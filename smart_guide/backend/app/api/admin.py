"""
管理后台API - 系统管理、数据看板、游客洞察
"""
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timedelta

from app.database import get_db, AdminUser, Tourist, Conversation, Feedback, ServiceLog
from app.services.ai_service import ai_service
from app.auth import create_token, hash_password, verify_password, get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== 数据模型 ====================

class AdminLogin(BaseModel):
    username: str
    password: str


class AdminUserCreate(BaseModel):
    username: str
    password: str
    role: str = "admin"


# ==================== API端点 ====================

@router.post("/login", summary="管理员登录")
async def admin_login(data: AdminLogin, db: Session = Depends(get_db)):
    """管理员登录 - 返回JWT Token"""
    user = db.query(AdminUser).filter(AdminUser.username == data.username).first()

    if not user:
        # 首次使用：创建默认管理员
        user = AdminUser(
            username="admin",
            password_hash=hash_password("admin123"),
            role="super_admin"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info("已创建默认管理员账户: admin/admin123")

    if not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    # 生成JWT Token
    token = create_token(user.id, user.username, user.role)

    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
        "token": token
    }


@router.post("/users", summary="创建管理员用户")
async def create_admin_user(
    data: AdminUserCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建新的管理员用户（需要super_admin权限）"""
    if current_user.get("role") != "super_admin":
        raise HTTPException(status_code=403, detail="权限不足")

    existing = db.query(AdminUser).filter(AdminUser.username == data.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = AdminUser(
        username=data.username,
        password_hash=hash_password(data.password),
        role=data.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"id": user.id, "username": user.username, "role": user.role}


@router.get("/dashboard", summary="数据大屏概览")
async def get_dashboard(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取数据大屏概览数据"""
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=7)

    # 今日服务人次
    today_services = db.query(Conversation).filter(
        Conversation.created_at >= today_start
    ).count()

    # 本周服务人次
    week_services = db.query(Conversation).filter(
        Conversation.created_at >= week_start
    ).count()

    # 总游客数
    total_tourists = db.query(Tourist).count()

    # 今日新增游客
    today_tourists = db.query(Tourist).filter(
        Tourist.created_at >= today_start
    ).count()

    # 活跃游客
    active_tourists = db.query(Tourist).filter(
        Tourist.last_active >= today_start
    ).count()

    # 热门问答
    hot_questions = db.query(
        Conversation.question,
        func.count(Conversation.id).label('count')
    ).group_by(Conversation.question).order_by(
        func.count(Conversation.id).desc()
    ).limit(10).all()

    # 满意度趋势（最近7天）
    satisfaction_trend = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        next_day = day + timedelta(days=1)

        day_feedbacks = db.query(Feedback).filter(
            Feedback.created_at >= day,
            Feedback.created_at < next_day
        ).all()

        avg_rating = 0
        if day_feedbacks:
            avg_rating = sum(f.rating for f in day_feedbacks) / len(day_feedbacks)

        satisfaction_trend.append({
            "date": day.strftime("%Y-%m-%d"),
            "avg_rating": round(avg_rating, 1),
            "count": len(day_feedbacks)
        })

    # 情感分布
    emotions = db.query(
        Conversation.emotion,
        func.count(Conversation.id).label('count')
    ).filter(
        Conversation.created_at >= week_start
    ).group_by(Conversation.emotion).all()

    emotion_distribution = {
        "positive": 0,
        "neutral": 0,
        "negative": 0
    }
    for emotion, count in emotions:
        if emotion in emotion_distribution:
            emotion_distribution[emotion] = count

    # 服务类型分布
    service_types = db.query(
        ServiceLog.service_type,
        func.count(ServiceLog.id).label('count')
    ).filter(
        ServiceLog.created_at >= week_start
    ).group_by(ServiceLog.service_type).all()

    # 每日对话趋势（最近7天）
    daily_trend = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        next_day = day + timedelta(days=1)
        count = db.query(Conversation).filter(
            Conversation.created_at >= day,
            Conversation.created_at < next_day
        ).count()
        daily_trend.append({
            "date": day.strftime("%Y-%m-%d"),
            "count": count
        })

    return {
        "overview": {
            "today_services": today_services,
            "week_services": week_services,
            "total_tourists": total_tourists,
            "today_tourists": today_tourists,
            "active_tourists": active_tourists
        },
        "hot_questions": [
            {"question": q[0][:50], "count": q[1]}
            for q in hot_questions if q[0]
        ],
        "satisfaction_trend": satisfaction_trend,
        "emotion_distribution": emotion_distribution,
        "service_distribution": [
            {"type": st[0], "count": st[1]}
            for st in service_types
        ],
        "daily_trend": daily_trend
    }


@router.get("/tourist-insights", summary="游客感受度报告")
async def get_tourist_insights(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """游客感受度分析报告 - 关注点分析、情感趋势、服务建议"""
    now = datetime.utcnow()
    start_date = now - timedelta(days=days)

    # 获取最近对话
    conversations = db.query(Conversation).filter(
        Conversation.created_at >= start_date
    ).all()

    # 情感分析
    texts = [c.question + " " + c.answer for c in conversations if c.question]
    sentiment_result = ai_service.analyze_sentiment(texts)


    # 游客关注点分析（使用jieba分词）
    from collections import Counter
    try:
        import jieba
        all_text = " ".join([c.question for c in conversations if c.question])
        words = jieba.lcut(all_text)

        # 过滤停用词
        stop_words = {"的", "了", "是", "在", "有", "我", "不", "也", "就", "都",
                      "和", "这", "那", "你", "吗", "吧", "啊", "呢", "了", "个",
                      "什么", "怎么", "如何", "哪里", "为什么", "可以", "没有",
                      "这个", "那个", "一个", "我们", "他们", "你们", "自己"}
        keywords = [w for w in words if len(w) > 1 and w not in stop_words]
        keyword_freq = Counter(keywords).most_common(20)
    except ImportError:
        keyword_freq = []

    # 评分统计
    feedbacks = db.query(Feedback).filter(
        Feedback.created_at >= start_date
    ).all()

    avg_rating = 0
    rating_distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    if feedbacks:
        avg_rating = sum(f.rating for f in feedbacks) / len(feedbacks)
        for f in feedbacks:
            rating_distribution[f.rating] = rating_distribution.get(f.rating, 0) + 1

    # 情感趋势（按天）
    sentiment_trend = []
    for i in range(days - 1, -1, -1):
        day = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
        next_day = day + timedelta(days=1)
        day_convs = db.query(Conversation).filter(
            Conversation.created_at >= day,
            Conversation.created_at < next_day
        ).all()
        day_texts = [c.question + " " + c.answer for c in day_convs if c.question]
        if day_texts:
            day_sentiment = ai_service.analyze_sentiment(day_texts)
            sentiment_trend.append({
                "date": day.strftime("%Y-%m-%d"),
                "positive": day_sentiment.get("positive", 0),
                "neutral": day_sentiment.get("neutral", 0),
                "negative": day_sentiment.get("negative", 0)
            })


    return {
        "period": f"最近{days}天",
        "total_conversations": len(conversations),
        "total_feedbacks": len(feedbacks),
        "sentiment_analysis": sentiment_result,
        "sentiment_trend": sentiment_trend,
        "tourist_focus": [
            {"keyword": kw, "frequency": freq}
            for kw, freq in keyword_freq
        ],
        "satisfaction": {
            "avg_rating": round(avg_rating, 2),
            "rating_distribution": rating_distribution,
            "total_ratings": len(feedbacks)
        },
        "suggestions": _generate_suggestions(sentiment_result, avg_rating, conversations)
    }


def _generate_suggestions(sentiment: dict, avg_rating: float, conversations: list) -> list:
    """生成服务建议"""
    suggestions = []

    total = sentiment.get("positive", 0) + sentiment.get("neutral", 0) + sentiment.get("negative", 0)
    if total > 0:
        negative_ratio = sentiment.get("negative", 0) / total
        if negative_ratio > 0.3:
            suggestions.append("⚠️ 负面反馈占比较高（{:.0%}），建议优化导游回答质量和互动体验".format(negative_ratio))

    if avg_rating < 3.5 and avg_rating > 0:
        suggestions.append("📊 游客满意度偏低（{:.1f}/5），建议检查知识库完整性和回答准确性".format(avg_rating))

    neutral_ratio = sentiment.get("neutral", 0) / total if total > 0 else 0
    if neutral_ratio > 0.6:
        suggestions.append("💡 中性反馈占比较高（{:.0%}），建议增加个性化推荐和情感互动".format(neutral_ratio))

    if len(conversations) < 10:
        suggestions.append("📈 交互数据较少，建议引导更多游客使用智能导览服务")

    if not suggestions:
        suggestions.append("✅ 整体服务状况良好，建议持续更新知识库内容，保持服务质量")

    return suggestions


@router.get("/service-logs", summary="服务日志")
async def get_service_logs(
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取服务日志"""
    total = db.query(ServiceLog).count()
    logs = db.query(ServiceLog).order_by(
        ServiceLog.created_at.desc()
    ).offset((page - 1) * size).limit(size).all()

    return {
        "total": total,
        "page": page,
        "size": size,
        "logs": [
            {
                "id": log.id,
                "service_type": log.service_type,
                "duration_ms": log.duration_ms,
                "is_success": log.is_success,
                "error_message": log.error_message,
                "created_at": log.created_at.isoformat() if log.created_at else ""
            }
            for log in logs
        ]
    }


@router.get("/tourists", summary="获取游客列表")
async def get_tourists(
    page: int = 1,
    size: int = 20,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取游客列表"""
    total = db.query(Tourist).count()
    tourists = db.query(Tourist).order_by(
        Tourist.last_active.desc()
    ).offset((page - 1) * size).limit(size).all()

    return {
        "total": total,
        "page": page,
        "size": size,
        "tourists": [
            {
                "id": t.id,
                "nickname": t.nickname,
                "interests": t.interests,
                "device_id": t.device_id[-8:] if t.device_id else "",
                "created_at": t.created_at.isoformat() if t.created_at else "",
                "last_active": t.last_active.isoformat() if t.last_active else ""
            }
            for t in tourists
        ]
    }
