"""
游客端API - 智能对话、路线推荐、语音交互、GPS定位
"""
import time
import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db, Tourist, Conversation, Feedback, ServiceLog, ScenicSpot
from app.services.ai_service import ai_service
from app.services.knowledge_service import knowledge_service
from app.config import SERVICE_CONFIG

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== 数据模型 ====================

class TouristRegister(BaseModel):
    device_id: str
    nickname: Optional[str] = None
    interests: Optional[List[str]] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    tourist_id: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class RouteRecommendRequest(BaseModel):
    tourist_id: int
    interests: List[str]
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class FeedbackRequest(BaseModel):
    tourist_id: int
    conversation_id: int
    rating: int
    content: Optional[str] = None


class LocationUpdate(BaseModel):
    tourist_id: int
    latitude: float
    longitude: float


# ==================== API端点 ====================

@router.post("/register", summary="游客注册/登录")
async def register_tourist(data: TouristRegister, db: Session = Depends(get_db)):
    """游客注册或登录（基于设备ID）"""
    tourist = db.query(Tourist).filter(Tourist.device_id == data.device_id).first()

    if tourist:
        # 更新信息
        if data.nickname:
            tourist.nickname = data.nickname
        if data.interests:
            tourist.interests = data.interests
        if data.latitude is not None:
            tourist.latitude = data.latitude
        if data.longitude is not None:
            tourist.longitude = data.longitude
        tourist.last_active = datetime.utcnow()
        db.commit()
        db.refresh(tourist)
        logger.info(f"游客登录: {tourist.nickname} (ID: {tourist.id})")
    else:
        # 新游客
        tourist = Tourist(
            device_id=data.device_id,
            nickname=data.nickname or f"游客_{data.device_id[-6:]}",
            interests=data.interests or [],
            latitude=data.latitude,
            longitude=data.longitude
        )
        db.add(tourist)
        db.commit()
        db.refresh(tourist)
        logger.info(f"新游客注册: {tourist.nickname} (ID: {tourist.id})")

    return {
        "id": tourist.id,
        "nickname": tourist.nickname,
        "interests": tourist.interests,
        "is_new": tourist.created_at == tourist.last_active
    }


@router.post("/chat", summary="智能对话")
async def chat(data: ChatRequest, db: Session = Depends(get_db)):
    """智能对话 - 基于知识库的问答"""
    start_time = time.time()

    try:
        # 获取知识库上下文
        context = await knowledge_service.get_context(data.message)

        # 获取数字人配置
        from app.database import DigitalHumanConfig
        dh_config = db.query(DigitalHumanConfig).filter(
            DigitalHumanConfig.is_active == True
        ).first()

        personality = dh_config.personality if dh_config else "热情、专业、耐心"

        # 调用AI服务
        result = await ai_service.chat(
            message=data.message,
            context=context,
            personality=personality
        )

        latency = time.time() - start_time

        # 保存对话记录
        session_id = data.session_id or f"session_{int(time.time())}"
        conversation = Conversation(
            tourist_id=data.tourist_id,
            session_id=session_id,
            question=data.message,
            answer=result.get("reply", ""),
            emotion=result.get("emotion", "neutral"),
            context_used=context[:500] if context else None,
            latency_ms=int(latency * 1000)
        )
        db.add(conversation)

        # 记录服务日志
        log = ServiceLog(
            service_type="chat",
            duration_ms=int(latency * 1000),
            is_success=True
        )
        db.add(log)
        db.commit()

        logger.info(f"对话完成: latency={latency:.2f}s, emotion={result.get('emotion')}")

        return {
            "reply": result.get("reply", ""),
            "emotion": result.get("emotion", "neutral"),
            "actions": result.get("actions", ["speak"]),
            "latency": round(latency, 2),
            "session_id": session_id,
            "conversation_id": conversation.id
        }

    except Exception as e:
        latency = time.time() - start_time
        logger.error(f"对话失败: {e}")

        # 记录失败日志
        log = ServiceLog(
            service_type="chat",
            duration_ms=int(latency * 1000),
            is_success=False,
            error_message=str(e)
        )
        db.add(log)
        db.commit()

        # 降级到模拟回复
        fallback = ai_service._mock_chat(data.message)
        return {
            "reply": fallback.get("reply", "抱歉，我现在有点忙，请稍后再试。"),
            "emotion": "neutral",
            "actions": ["speak"],
            "latency": round(latency, 2),
            "session_id": data.session_id or f"session_{int(time.time())}",
            "conversation_id": 0
        }


@router.post("/recommend-route", summary="个性化路线推荐")
async def recommend_route(data: RouteRecommendRequest, db: Session = Depends(get_db)):
    """根据游客兴趣推荐游览路线"""
    start_time = time.time()

    try:
        # 获取附近景点
        spots_query = db.query(ScenicSpot).filter(ScenicSpot.is_active == True)

        # 如果有GPS坐标，按距离排序
        if data.latitude and data.longitude:
            spots = spots_query.all()
            # 简单距离计算（1度≈111km）
            def calc_distance(spot):
                if spot.latitude and spot.longitude:
                    return ((spot.latitude - data.latitude) ** 2 +
                            (spot.longitude - data.longitude) ** 2) ** 0.5 * 111
                return float('inf')
            spots.sort(key=calc_distance)
        else:
            spots = spots_query.limit(20).all()

        # 根据兴趣过滤和推荐
        recommended = []
        for spot in spots:
            spot_tags = spot.tags or []
            # 计算兴趣匹配度
            match_score = 0
            for interest in data.interests:
                if interest in spot.name or interest in (spot.description or ""):
                    match_score += 2
                if interest in spot_tags:
                    match_score += 3
                if interest in spot.category:
                    match_score += 1

            if match_score > 0 or len(recommended) < 5:
                recommended.append({
                    "id": spot.id,
                    "name": spot.name,
                    "description": (spot.description or "")[:200],
                    "category": spot.category,
                    "opening_hours": spot.opening_hours,
                    "match_score": match_score,
                    "distance": round(calc_distance(spot), 1) if data.latitude and spot.latitude else None
                })

        # 按匹配度排序
        recommended.sort(key=lambda x: x["match_score"], reverse=True)

        # 生成路线建议
        routes = _generate_routes(recommended[:10], data.interests)

        # 记录服务日志
        log = ServiceLog(
            service_type="recommend",
            duration_ms=int((time.time() - start_time) * 1000),
            is_success=True
        )
        db.add(log)
        db.commit()

        return {
            "routes": routes,
            "spots": recommended[:15],
            "total_spots": len(recommended)
        }

    except Exception as e:
        logger.error(f"路线推荐失败: {e}")
        return {
            "routes": [],
            "spots": [],
            "total_spots": 0,
            "error": str(e)
        }


def _generate_routes(spots: list, interests: list) -> list:
    """根据景点生成推荐路线"""
    if not spots:
        return []

    routes = []
    route_names = {
        "历史文化": "文化探索之旅",
        "自然风光": "自然风光之旅",
        "美食体验": "美食寻味之旅",
        "亲子游玩": "亲子欢乐之旅",
        "休闲度假": "休闲度假之旅"
    }

    # 根据兴趣生成路线
    for interest in interests:
        matched = [s for s in spots if s["match_score"] > 0 and interest in (s.get("category", "") + s.get("name", ""))]
        if matched:
            route_name = route_names.get(interest, f"{interest}主题路线")
            routes.append({
                "id": f"route_{interest}",
                "name": route_name,
                "description": f"为您精心设计的{interest}主题游览路线，涵盖{len(matched)}个相关景点",
                "duration": f"约{len(matched) * 0.5}小时",
                "spots": matched[:5],
                "interest": interest
            })

    # 如果没有匹配的路线，生成综合路线
    if not routes:
        routes.append({
            "id": "route_comprehensive",
            "name": "经典全景路线",
            "description": f"涵盖景区最受欢迎的{min(len(spots), 5)}个景点，适合初次到访的游客",
            "duration": f"约{min(len(spots), 5) * 0.5}小时",
            "spots": spots[:5],
            "interest": "综合"
        })

    return routes


@router.post("/feedback", summary="提交反馈")
async def submit_feedback(data: FeedbackRequest, db: Session = Depends(get_db)):
    """提交对话反馈评分"""
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(status_code=400, detail="评分必须在1-5之间")

    feedback = Feedback(
        tourist_id=data.tourist_id,
        conversation_id=data.conversation_id,
        rating=data.rating,
        content=data.content
    )
    db.add(feedback)

    # 标记对话已反馈
    conversation = db.query(Conversation).filter(
        Conversation.id == data.conversation_id
    ).first()
    if conversation:
        conversation.is_feedback = True

    db.commit()

    return {"success": True, "message": "感谢您的反馈！"}


@router.get("/history/{tourist_id}", summary="获取对话历史")
async def get_history(tourist_id: int, db: Session = Depends(get_db)):
    """获取游客对话历史"""
    conversations = db.query(Conversation).filter(
        Conversation.tourist_id == tourist_id
    ).order_by(Conversation.created_at.desc()).limit(50).all()

    return {
        "history": [
            {
                "id": c.id,
                "question": c.question,
                "answer": c.answer[:200],
                "emotion": c.emotion,
                "latency_ms": c.latency_ms,
                "is_feedback": c.is_feedback,
                "created_at": c.created_at.isoformat() if c.created_at else ""
            }
            for c in conversations
        ],
        "total": len(conversations)
    }


@router.get("/scenic-spots", summary="获取景点列表")
async def get_scenic_spots(
    category: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """获取景点列表，支持按分类筛选和GPS距离排序"""
    query = db.query(ScenicSpot).filter(ScenicSpot.is_active == True)

    if category:
        query = query.filter(ScenicSpot.category == category)

    spots = query.all()

    # 如果有GPS坐标，计算距离
    result = []
    for spot in spots:
        distance = None
        if latitude and longitude and spot.latitude and spot.longitude:
            distance = round(
                ((spot.latitude - latitude) ** 2 +
                 (spot.longitude - longitude) ** 2) ** 0.5 * 111,
                1
            )

        result.append({
            "id": spot.id,
            "name": spot.name,
            "description": spot.description,
            "category": spot.category,
            "opening_hours": spot.opening_hours,
            "address": spot.address,
            "latitude": spot.latitude,
            "longitude": spot.longitude,
            "distance": distance,
            "tags": spot.tags or []
        })

    # 按距离排序
    if latitude and longitude:
        result.sort(key=lambda x: x["distance"] if x["distance"] is not None else float('inf'))

    return {"spots": result, "total": len(result)}


@router.post("/location", summary="更新游客位置")
async def update_location(data: LocationUpdate, db: Session = Depends(get_db)):
    """更新游客GPS位置"""
    tourist = db.query(Tourist).filter(Tourist.id == data.tourist_id).first()
    if not tourist:
        raise HTTPException(status_code=404, detail="游客不存在")

    tourist.latitude = data.latitude
    tourist.longitude = data.longitude
    tourist.last_active = datetime.utcnow()
    db.commit()

    # 查找附近景点
    nearby_spots = db.query(ScenicSpot).filter(
        ScenicSpot.is_active == True
    ).all()

    nearby = []
    for spot in nearby_spots:
        if spot.latitude and spot.longitude:
            distance = ((spot.latitude - data.latitude) ** 2 +
                        (spot.longitude - data.longitude) ** 2) ** 0.5 * 111
            if distance < 1.0:  # 1公里内
                nearby.append({
                    "id": spot.id,
                    "name": spot.name,
                    "distance": round(distance, 2)
                })

    return {
        "success": True,
        "nearby_spots": nearby,
        "nearby_count": len(nearby)
    }


@router.post("/voice-chat", summary="语音对话")
async def voice_chat(
    audio: UploadFile = File(...),
    session_id: Optional[str] = None,
    tourist_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """语音对话 - 语音识别+智能回答"""
    start_time = time.time()

    try:
        # 读取音频文件
        audio_content = await audio.read()

        # 使用 faster-whisper 进行语音识别
        recognized_text = ""
        try:
            from app.api.voice import _whisper_recognize
            text, confidence = await _whisper_recognize(audio_content)
            if text:
                recognized_text = text
                logger.info(f"语音识别结果: {recognized_text} (置信度: {confidence})")
        except Exception as e:
            logger.warning(f"语音识别失败，使用默认文本: {e}")

        if not recognized_text:
            recognized_text = "你好，请介绍一下景区"
            logger.info("使用默认语音识别文本")

        # 获取知识库上下文
        context = await knowledge_service.get_context(recognized_text)

        # 调用AI服务
        result = await ai_service.chat(
            message=recognized_text,
            context=context
        )

        latency = time.time() - start_time

        # 保存对话记录
        conversation = Conversation(
            tourist_id=tourist_id,
            session_id=session_id or f"voice_{int(time.time())}",
            question=f"[语音] {recognized_text}",
            answer=result.get("reply", ""),
            emotion=result.get("emotion", "neutral"),
            latency_ms=int(latency * 1000)
        )
        db.add(conversation)
        db.commit()

        return {
            "recognized_text": recognized_text,
            "reply": result.get("reply", ""),
            "emotion": result.get("emotion", "neutral"),
            "latency": round(latency, 2)
        }

    except Exception as e:
        logger.error(f"语音对话失败: {e}")
        return {
            "recognized_text": "",
            "reply": "抱歉，语音识别暂时不可用，请使用文字输入。",
            "emotion": "neutral",
            "latency": round(time.time() - start_time, 2)
        }
