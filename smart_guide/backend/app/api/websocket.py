"""
WebSocket API - 实时通信、数字人驱动
"""
import json
import asyncio
import logging
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session

from app.database import get_db, Conversation, ServiceLog
from app.services.ai_service import ai_service
from app.services.knowledge_service import knowledge_service
from app.services.digital_human_service import digital_human_service

logger = logging.getLogger(__name__)
router = APIRouter()


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
        self.connection_info: dict[str, dict] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_info[client_id] = {
            "connected_at": asyncio.get_event_loop().time(),
            "message_count": 0
        }
        logger.info(f"WebSocket连接: {client_id}")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.connection_info:
            del self.connection_info[client_id]
        logger.info(f"WebSocket断开: {client_id}")

    async def send_message(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.error(f"发送消息失败 {client_id}: {e}")
                self.disconnect(client_id)

    async def broadcast(self, message: dict):
        """广播消息给所有连接"""
        disconnected = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(client_id)

        for client_id in disconnected:
            self.disconnect(client_id)

    def get_stats(self) -> dict:
        """获取连接统计"""
        return {
            "active_connections": len(self.active_connections),
            "connections": [
                {
                    "client_id": cid,
                    "info": info
                }
                for cid, info in self.connection_info.items()
            ]
        }


manager = ConnectionManager()


@router.websocket("/chat/{client_id}")
async def websocket_chat(websocket: WebSocket, client_id: str):
    """WebSocket实时对话"""
    await manager.connect(websocket, client_id)

    try:
        # 发送欢迎消息
        await manager.send_message(client_id, {
            "type": "welcome",
            "message": "欢迎使用灵境智游智能导览系统！",
            "client_id": client_id
        })

        while True:
            # 接收消息
            data = await websocket.receive_text()
            message = json.loads(data)

            # 更新消息计数
            if client_id in manager.connection_info:
                manager.connection_info[client_id]["message_count"] += 1

            msg_type = message.get("type", "chat")
            content = message.get("content", "")

            if msg_type == "ping":
                # 心跳检测
                await manager.send_message(client_id, {
                    "type": "pong",
                    "timestamp": asyncio.get_event_loop().time()
                })
                continue

            elif msg_type == "chat":
                # 智能对话
                await handle_chat_message(client_id, content, message)

            elif msg_type == "voice":
                # 语音消息
                await handle_voice_message(client_id, content, message)

            elif msg_type == "emotion":
                # 情感反馈
                await manager.send_message(client_id, {
                    "type": "emotion_ack",
                    "emotion": content
                })

            elif msg_type == "typing":
                # 输入状态
                await manager.send_message(client_id, {
                    "type": "typing_ack",
                    "status": content
                })

    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket错误 {client_id}: {e}")
        manager.disconnect(client_id)


async def handle_chat_message(client_id: str, content: str, message: dict):
    """处理对话消息"""
    try:
        # 发送"正在输入"状态
        await manager.send_message(client_id, {
            "type": "status",
            "status": "thinking"
        })

        # 获取知识库上下文
        context = await knowledge_service.get_context(content)

        # 调用AI服务
        result = await ai_service.chat(
            message=content,
            context=context
        )

        reply = result.get("reply", "")
        emotion = result.get("emotion", "neutral")

        # 生成数字人动作
        expression = digital_human_service.generate_expression(emotion)
        lip_sync = digital_human_service.generate_lip_sync(reply)
        gesture = digital_human_service.generate_gesture(emotion, "speak")

        # 发送回复
        await manager.send_message(client_id, {
            "type": "reply",
            "content": reply,
            "emotion": emotion,
            "digital_human": {
                "expression": expression,
                "lip_sync": lip_sync,
                "gesture": gesture
            },
            "actions": result.get("actions", ["speak"])
        })

    except Exception as e:
        logger.error(f"对话处理失败: {e}")
        await manager.send_message(client_id, {
            "type": "error",
            "message": "抱歉，处理您的消息时出现错误，请稍后再试。"
        })


async def handle_voice_message(client_id: str, content: str, message: dict):
    """处理语音消息"""
    try:
        await manager.send_message(client_id, {
            "type": "status",
            "status": "processing_voice"
        })

        # 语音识别 - 如果 content 是 base64 编码的音频数据，尝试解码识别
        recognized_text = content  # 默认将 content 作为已识别文本
        import base64
        try:
            # 尝试将 content 作为 base64 音频数据解码并识别
            audio_bytes = base64.b64decode(content)
            if len(audio_bytes) > 100:  # 有效的音频数据
                from app.api.voice import _whisper_recognize
                text, confidence = await _whisper_recognize(audio_bytes)
                if text:
                    recognized_text = text
                    logger.info(f"WebSocket语音识别结果: {recognized_text} (置信度: {confidence})")
        except Exception:
            # 如果解码失败，content 本身就是文本
            pass

        # 获取知识库上下文
        context = await knowledge_service.get_context(recognized_text)

        # 调用AI服务
        result = await ai_service.chat(
            message=recognized_text,
            context=context
        )

        reply = result.get("reply", "")
        emotion = result.get("emotion", "neutral")

        # 生成数字人动作
        expression = digital_human_service.generate_expression(emotion)
        lip_sync = digital_human_service.generate_lip_sync(reply)
        gesture = digital_human_service.generate_gesture(emotion, "speak")

        await manager.send_message(client_id, {
            "type": "voice_reply",
            "recognized_text": recognized_text,
            "content": reply,
            "emotion": emotion,
            "digital_human": {
                "expression": expression,
                "lip_sync": lip_sync,
                "gesture": gesture
            }
        })

    except Exception as e:
        logger.error(f"语音处理失败: {e}")
        await manager.send_message(client_id, {
            "type": "error",
            "message": "语音处理失败，请重试。"
        })


@router.get("/connections", summary="获取WebSocket连接状态")
async def get_connections():
    """获取当前WebSocket连接状态"""
    return manager.get_stats()
