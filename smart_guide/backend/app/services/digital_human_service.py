"""
数字人服务 - 表情驱动、口型同步、手势动作
为2D Canvas数字人提供动画参数
"""
import math
import random
import logging
from typing import Dict, List, Optional
from datetime import datetime

from app.database import SessionLocal, DigitalHumanConfig

logger = logging.getLogger(__name__)


class DigitalHumanService:
    """数字人服务"""

    def __init__(self):
        self._active_config = None
        self._last_config_refresh = None

    def get_active_config(self) -> Dict:
        """获取当前激活的数字人配置"""
        db = SessionLocal()
        try:
            config = db.query(DigitalHumanConfig).filter(
                DigitalHumanConfig.is_active == True
            ).first()

            if not config:
                config = db.query(DigitalHumanConfig).first()

            if config:
                return {
                    "id": config.id,
                    "name": config.name,
                    "model_type": config.model_type,
                    "avatar_url": config.avatar_url,
                    "voice_type": config.voice_type,
                    "costume": config.costume,
                    "greeting": config.greeting,
                    "personality": config.personality,
                    "hair_style": config.hair_style,
                    "hair_color": config.hair_color,
                    "eye_color": config.eye_color,
                    "skin_tone": config.skin_tone,
                    "costume_color": config.costume_color,
                    "accessory": config.accessory,
                    "background_style": config.background_style,
                    "voice_speed": config.voice_speed,
                    "voice_pitch": config.voice_pitch
                }

            return self._get_default_config()

        finally:
            db.close()

    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            "id": 0,
            "name": "小灵",
            "model_type": "canvas2d",
            "avatar_url": "",
            "voice_type": "xiaoyun",
            "costume": "modern",
            "greeting": "您好！欢迎来到景区，我是您的智能导游小灵，很高兴为您服务！",
            "personality": "热情、专业、耐心",
            "hair_style": "long",
            "hair_color": "#4a3728",
            "eye_color": "#333333",
            "skin_tone": "#ffe0bd",
            "costume_color": "#5a6fd6",
            "accessory": "none",
            "background_style": "gradient",
            "voice_speed": "1.0",
            "voice_pitch": "1.1"
        }

    async def get_all_configs(self) -> List[Dict]:
        """获取所有数字人配置"""
        db = SessionLocal()
        try:
            configs = db.query(DigitalHumanConfig).order_by(
                DigitalHumanConfig.updated_at.desc()
            ).all()

            return [
                {
                    "id": c.id,
                    "name": c.name,
                    "model_type": c.model_type,
                    "voice_type": c.voice_type,
                    "costume": c.costume,
                    "is_active": c.is_active,
                    "created_at": c.created_at.isoformat() if c.created_at else "",
                    "updated_at": c.updated_at.isoformat() if c.updated_at else ""
                }
                for c in configs
            ]
        finally:
            db.close()

    async def create_config(self, data: dict) -> Dict:
        """创建新的数字人配置"""
        db = SessionLocal()
        try:
            config = DigitalHumanConfig(
                name=data.get("name", "默认导游"),
                model_type=data.get("model_type", "canvas2d"),
                avatar_url=data.get("avatar_url", ""),
                voice_type=data.get("voice_type", "xiaoyun"),
                costume=data.get("costume", "modern"),
                greeting=data.get("greeting", "您好！欢迎来到景区！"),
                personality=data.get("personality", "热情、专业、耐心"),
                hair_style=data.get("hair_style", "long"),
                hair_color=data.get("hair_color", "#4a3728"),
                eye_color=data.get("eye_color", "#333333"),
                skin_tone=data.get("skin_tone", "#ffe0bd"),
                costume_color=data.get("costume_color", "#5a6fd6"),
                accessory=data.get("accessory", "none"),
                background_style=data.get("background_style", "gradient"),
                voice_speed=data.get("voice_speed", "1.0"),
                voice_pitch=data.get("voice_pitch", "1.1")
            )
            db.add(config)
            db.commit()
            db.refresh(config)
            return {"id": config.id, "name": config.name, "message": "创建成功"}
        except Exception as e:
            db.rollback()
            raise
        finally:
            db.close()

    async def update_config(self, config_id: int, data: dict) -> Dict:
        """更新数字人配置"""
        db = SessionLocal()
        try:
            config = db.query(DigitalHumanConfig).filter(
                DigitalHumanConfig.id == config_id
            ).first()

            if not config:
                raise ValueError("配置不存在")

            # 更新字段
            updatable_fields = [
                "name", "model_type", "avatar_url", "voice_type", "costume",
                "greeting", "personality", "hair_style", "hair_color", "eye_color",
                "skin_tone", "costume_color", "accessory", "background_style",
                "voice_speed", "voice_pitch", "is_active"
            ]

            for field in updatable_fields:
                if field in data:
                    setattr(config, field, data[field])

            db.commit()
            db.refresh(config)

            return {"id": config.id, "name": config.name, "message": "更新成功"}
        except ValueError:
            raise
        except Exception as e:
            db.rollback()
            raise
        finally:
            db.close()

    def generate_expression(self, emotion: str) -> Dict:
        """根据情感生成表情参数"""
        expressions = {
            "neutral": {
                "eyebrow": 0.0,
                "eyeOpen": 1.0,
                "mouthSmile": 0.0,
                "mouthOpen": 0.0,
                "blush": 0.0
            },
            "happy": {
                "eyebrow": 0.3,
                "eyeOpen": 1.2,
                "mouthSmile": 0.8,
                "mouthOpen": 0.2,
                "blush": 0.3
            },
            "sad": {
                "eyebrow": -0.3,
                "eyeOpen": 0.7,
                "mouthSmile": -0.5,
                "mouthOpen": 0.1,
                "blush": 0.0
            },
            "angry": {
                "eyebrow": -0.5,
                "eyeOpen": 1.3,
                "mouthSmile": -0.3,
                "mouthOpen": 0.3,
                "blush": 0.1
            },
            "surprised": {
                "eyebrow": 0.6,
                "eyeOpen": 1.5,
                "mouthSmile": 0.0,
                "mouthOpen": 0.7,
                "blush": 0.0
            },
            "fearful": {
                "eyebrow": 0.5,
                "eyeOpen": 1.4,
                "mouthSmile": -0.2,
                "mouthOpen": 0.4,
                "blush": 0.0
            },
            "disgusted": {
                "eyebrow": -0.2,
                "eyeOpen": 0.8,
                "mouthSmile": -0.4,
                "mouthOpen": 0.2,
                "blush": 0.0
            },
            "contemptuous": {
                "eyebrow": 0.1,
                "eyeOpen": 0.9,
                "mouthSmile": -0.3,
                "mouthOpen": 0.1,
                "blush": 0.0
            }
        }

        return expressions.get(emotion, expressions["neutral"])

    def generate_lip_sync(self, text: str) -> List[Dict]:
        """根据文本生成口型同步数据"""
        if not text:
            return []

        frames = []
        # 将文本按字符分割，生成口型帧
        for i, char in enumerate(text):
            # 根据字符类型生成不同的口型
            if char in 'aeiouAEIOU':
                mouth_open = 0.8
                mouth_shape = 'wide'
            elif char in 'bpm':
                mouth_open = 0.3
                mouth_shape = 'closed'
            elif char in 'fvw':
                mouth_open = 0.4
                mouth_shape = 'narrow'
            elif char in 'sz':
                mouth_open = 0.5
                mouth_shape = 'narrow'
            elif char in '.,!?;:':
                mouth_open = 0.2
                mouth_shape = 'neutral'
            elif char == ' ':
                mouth_open = 0.1
                mouth_shape = 'neutral'
            else:
                mouth_open = 0.6
                mouth_shape = 'neutral'

            frames.append({
                "index": i,
                "char": char,
                "mouthOpen": mouth_open,
                "mouthShape": mouth_shape,
                "timestamp": i * 0.1  # 每帧0.1秒
            })

        return frames

    def generate_gesture(self, emotion: str = "neutral", action_type: str = "speak") -> Dict:
        """生成手势动作"""
        gestures = {
            "speak": {
                "neutral": {"type": "hand_gesture", "armAngle": 15, "handOpen": 0.5, "speed": 1.0},
                "happy": {"type": "hand_gesture", "armAngle": 30, "handOpen": 0.8, "speed": 1.2},
                "sad": {"type": "hand_gesture", "armAngle": -10, "handOpen": 0.3, "speed": 0.6},
                "angry": {"type": "hand_gesture", "armAngle": 45, "handOpen": 0.9, "speed": 1.5},
                "surprised": {"type": "hand_gesture", "armAngle": 60, "handOpen": 1.0, "speed": 1.3}
            },
            "wave": {
                "neutral": {"type": "wave", "armAngle": 45, "handOpen": 0.7, "speed": 0.8},
                "happy": {"type": "wave", "armAngle": 60, "handOpen": 0.9, "speed": 1.0}
            },
            "point": {
                "neutral": {"type": "point", "armAngle": 30, "handOpen": 0.6, "speed": 0.7}
            },
            "idle": {
                "neutral": {"type": "idle", "armAngle": 5, "handOpen": 0.2, "speed": 0.3}
            }
        }

        action_gestures = gestures.get(action_type, gestures["speak"])
        return action_gestures.get(emotion, action_gestures["neutral"])

    def generate_idle_animation(self) -> Dict:
        """生成空闲时的微表情动画"""
        # 随机选择空闲动作
        idle_actions = [
            {"type": "blink", "duration": 0.1, "intensity": 1.0},
            {"type": "head_tilt", "duration": 0.5, "intensity": 0.2},
            {"type": "smile", "duration": 0.3, "intensity": 0.1},
            {"type": "breathe", "duration": 1.0, "intensity": 0.05}
        ]

        return random.choice(idle_actions)


# 全局单例
digital_human_service = DigitalHumanService()
