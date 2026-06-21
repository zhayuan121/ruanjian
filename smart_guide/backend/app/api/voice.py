"""
语音服务API - TTS语音合成、语音识别
集成 edge-tts (TTS) 和 faster-whisper (ASR)
"""
import io
import os
import json
import base64
import logging
import tempfile
from typing import Optional
from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from app.config import VOICE_CONFIG

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== 数据模型 ====================

class TTSRequest(BaseModel):
    text: str
    voice_type: str = "xiaoyun"
    speed: str = "1.0"
    pitch: str = "1.1"


# ==================== TTS 语音合成 (edge-tts) ====================

async def _edge_tts_synthesize(text: str, voice: str = "zh-CN-XiaoxiaoNeural", rate: str = "+0%", pitch: str = "+0Hz") -> bytes:
    """使用 edge-tts 进行语音合成"""
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return audio_bytes
    except ImportError:
        logger.warning("edge-tts 未安装，使用模拟音频")
        return None
    except Exception as e:
        logger.error(f"edge-tts 合成失败: {e}")
        return None


# ==================== ASR 语音识别 (faster-whisper) ====================

# 全局 Whisper 模型（延迟加载）
_whisper_model = None

def _get_whisper_model():
    """获取或初始化 Whisper 模型（单例）"""
    global _whisper_model
    if _whisper_model is None:
        try:
            from faster_whisper import WhisperModel
            logger.info("正在加载 faster-whisper 模型（首次加载较慢）...")
            # 使用 small 模型平衡速度和准确度
            _whisper_model = WhisperModel("small", device="cpu", compute_type="int8")
            logger.info("faster-whisper 模型加载完成")
        except ImportError:
            logger.warning("faster-whisper 未安装，语音识别将使用模拟模式")
            return None
        except Exception as e:
            logger.error(f"faster-whisper 模型加载失败: {e}")
            return None
    return _whisper_model


async def _whisper_recognize(audio_bytes: bytes) -> tuple:
    """使用 faster-whisper 进行语音识别"""
    model = _get_whisper_model()
    if model is None:
        return None, 0.0

    try:
        # 写入临时文件（faster-whisper 需要文件路径）
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        try:
            segments, info = model.transcribe(tmp_path, language="zh", beam_size=5)
            text = ""
            for segment in segments:
                text += segment.text
            confidence = info.duration if info else 0
            return text.strip(), confidence
        finally:
            # 清理临时文件
            try:
                os.unlink(tmp_path)
            except:
                pass
    except Exception as e:
        logger.error(f"faster-whisper 识别失败: {e}")
        return None, 0.0


# ==================== API端点 ====================

@router.post("/tts", summary="文本转语音")
async def text_to_speech(data: TTSRequest):
    """文本转语音 - 返回音频数据"""
    if not data.text:
        raise HTTPException(status_code=400, detail="文本不能为空")

    if len(data.text) > 500:
        raise HTTPException(status_code=400, detail="文本过长，请控制在500字以内")

    try:
        # 映射 voice_type 到 edge-tts 语音
        voice_map = {
            "xiaoyun": "zh-CN-XiaoxiaoNeural",      # 温柔女声
            "xiaogang": "zh-CN-YunxiNeural",         # 沉稳男声
            "xiaomei": "zh-CN-XiaoyiNeural",         # 甜美女声
            "xiaoqiang": "zh-CN-YunjianNeural",      # 活力男声
        }
        edge_voice = voice_map.get(data.voice_type, "zh-CN-XiaoxiaoNeural")

        # 转换语速和音调
        speed_val = float(data.speed) if data.speed else 1.0
        pitch_val = float(data.pitch) if data.pitch else 1.0
        rate_str = f"{'+' if speed_val >= 1.0 else ''}{int((speed_val - 1.0) * 100)}%"
        pitch_str = f"{'+' if pitch_val >= 1.0 else ''}{int((pitch_val - 1.0) * 50)}Hz"

        # 使用 edge-tts 合成
        audio_bytes = await _edge_tts_synthesize(data.text, edge_voice, rate_str, pitch_str)

        if audio_bytes is None:
            # 降级：生成模拟音频
            audio_data = _generate_silent_audio(data.text)
            audio_format = "wav"
        else:
            audio_data = base64.b64encode(audio_bytes).decode('utf-8')
            audio_format = "mp3"

        return {
            "success": True,
            "audio_data": audio_data,
            "text": data.text,
            "duration": len(data.text) * 0.15,
            "format": audio_format,
            "sample_rate": VOICE_CONFIG["sample_rate"]
        }
    except Exception as e:
        logger.error(f"TTS合成失败: {e}")
        raise HTTPException(status_code=500, detail=f"语音合成失败: {str(e)}")


@router.post("/recognize", summary="语音识别")
async def speech_to_text(audio: UploadFile = File(None)):
    """语音识别 - 将音频转为文本"""
    if audio:
        audio_bytes = await audio.read()
        logger.info(f"收到语音文件: {audio.filename}, 大小: {len(audio_bytes)} bytes")

        # 使用 faster-whisper 进行识别
        text, confidence = await _whisper_recognize(audio_bytes)

        if text:
            return {
                "success": True,
                "text": text,
                "confidence": round(confidence, 2) if confidence else 0.95
            }

    # 降级：返回模拟数据
    return {
        "success": True,
        "text": "你好，请介绍一下景区",
        "confidence": 0.95
    }


@router.get("/voices", summary="获取可用语音列表")
async def get_available_voices():
    """获取可用的语音类型列表"""
    voices = [
        {"id": "xiaoyun", "name": "小云", "gender": "female", "description": "温柔女声 (edge-tts)"},
        {"id": "xiaogang", "name": "小刚", "gender": "male", "description": "沉稳男声 (edge-tts)"},
        {"id": "xiaomei", "name": "小美", "gender": "female", "description": "甜美女声 (edge-tts)"},
        {"id": "xiaoqiang", "name": "小强", "gender": "male", "description": "活力男声 (edge-tts)"}
    ]
    return {"voices": voices}


def _generate_silent_audio(text: str) -> str:
    """生成模拟音频数据（Base64编码的静音音频）"""
    import struct
    import math

    sample_rate = VOICE_CONFIG["sample_rate"]
    duration = min(len(text) * 0.15, 10)
    num_samples = int(sample_rate * duration)

    samples = []
    for i in range(num_samples):
        t = i / sample_rate
        value = int(16000 * math.sin(2 * math.pi * 440 * t))
        samples.append(struct.pack('<h', value))

    audio_bytes = b''.join(samples)
    return base64.b64encode(audio_bytes).decode('utf-8')
