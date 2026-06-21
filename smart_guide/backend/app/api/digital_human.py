"""
数字人API - 形象配置、表情驱动、口型同步
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db, DigitalHumanConfig
from app.services.digital_human_service import digital_human_service
from app.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== API端点 ====================

@router.get("/config", summary="获取当前激活的配置")
async def get_active_config():
    """获取当前激活的数字人配置"""
    config = digital_human_service.get_active_config()
    return config


@router.get("/configs", summary="获取所有配置")
async def get_all_configs():
    """获取所有数字人配置"""
    configs = await digital_human_service.get_all_configs()
    return configs


@router.post("/config", summary="创建新配置")
async def create_config(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """创建新的数字人配置"""
    try:
        config = await digital_human_service.create_config(data)
        return config
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/config/{config_id}", summary="更新配置")
async def update_config(
    config_id: int,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """更新数字人配置"""
    try:
        config = await digital_human_service.update_config(config_id, data)
        return config
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/expressions/{emotion}", summary="获取表情参数")
async def get_expression(emotion: str):
    """根据情感获取表情参数"""
    valid_emotions = ["neutral", "happy", "sad", "angry", "surprised", "fearful", "disgusted", "contemptuous"]
    if emotion not in valid_emotions:
        emotion = "neutral"
    expression = digital_human_service.generate_expression(emotion)
    return expression


@router.post("/lip-sync", summary="生成口型同步数据")
async def generate_lip_sync(data: dict):
    """根据文本生成口型同步数据"""
    text = data.get("text", "")
    if not text:
        return {"frames": []}
    frames = digital_human_service.generate_lip_sync(text)
    return {"frames": frames, "total_frames": len(frames)}


@router.post("/gesture", summary="生成手势动作")
async def generate_gesture(data: dict):
    """生成数字人手势动作"""
    emotion = data.get("emotion", "neutral")
    action_type = data.get("action_type", "speak")
    gesture = digital_human_service.generate_gesture(emotion, action_type)
    return gesture



@router.get("/idle-animation", summary="生成空闲动画")
async def get_idle_animation():
    """生成空闲时的微表情动画"""
    animation = digital_human_service.generate_idle_animation()
    return animation
