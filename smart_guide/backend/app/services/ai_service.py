"""
AI服务 - 大模型对话、情感分析、意图识别
支持通义千问API和本地模型两种模式
"""
import json
import time
import random
import logging
from typing import Dict, List, Optional
from datetime import datetime

from app.config import AI_CONFIG, SERVICE_CONFIG

logger = logging.getLogger(__name__)


class AIService:
    """AI服务 - 支持 DeepSeek、通义千问等兼容 OpenAI API 格式的大模型"""

    def __init__(self):
        # 优先使用 DeepSeek，其次通义千问
        if AI_CONFIG["deepseek"]["api_key"]:
            self.api_key = AI_CONFIG["deepseek"]["api_key"]
            self.base_url = AI_CONFIG["deepseek"]["base_url"]
            self.model = AI_CONFIG["deepseek"]["model"]
            self.provider = "deepseek"
        elif AI_CONFIG["qwen"]["api_key"]:
            self.api_key = AI_CONFIG["qwen"]["api_key"]
            self.base_url = AI_CONFIG["qwen"]["base_url"]
            self.model = AI_CONFIG["qwen"]["model"]
            self.provider = "qwen"
        else:
            self.api_key = ""
            self.base_url = ""
            self.model = ""
            self.provider = "mock"
        self.timeout = SERVICE_CONFIG["api_timeout"]

    async def chat(self, message: str, context: str = "", personality: str = "热情、专业、耐心") -> Dict:
        """智能对话"""
        if self.api_key:
            return await self._llm_chat(message, context, personality)
        else:
            return self._mock_chat(message, context)

    async def _llm_chat(self, message: str, context: str, personality: str) -> Dict:
        """使用大模型API进行对话（兼容 OpenAI 格式）"""
        import httpx

        system_prompt = f"""你是景区智能导游，性格{personality}。
你的任务是根据知识库内容回答游客问题，提供热情、专业的导览服务。

回答要求：
1. 基于知识库内容回答，不要编造信息
2. 回答简洁明了，控制在200字以内
3. 语气热情友好，体现{personality}的性格特点
4. 适当使用表情符号增加亲和力
5. 如果不知道答案，诚实告知并建议游客咨询景区服务中心

知识库上下文：
{context if context else "暂无相关知识库内容，请根据常识回答"}
"""

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": message}
                        ],
                        "temperature": 0.7,
                        "max_tokens": 500
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    reply = data["choices"][0]["message"]["content"]
                    emotion = self._detect_emotion(message, reply)
                    return {
                        "reply": reply,
                        "emotion": emotion,
                        "actions": ["speak", "gesture"]
                    }
                else:
                    logger.warning(f"API请求失败 ({self.provider}): {response.status_code}")
                    return self._mock_chat(message, context)

        except httpx.TimeoutException:
            logger.warning(f"API请求超时 ({self.provider})，使用模拟回复")
            return self._mock_chat(message, context)
        except Exception as e:
            logger.error(f"API请求异常 ({self.provider}): {e}")
            return self._mock_chat(message, context)

    def _mock_chat(self, message: str, context: str = "") -> Dict:
        """模拟对话（API不可用时降级使用）"""
        message_lower = message.lower()

        # 问候类
        if any(word in message for word in ["你好", "您好", "嗨", "hello", "hi"]):
            replies = [
                "您好！欢迎来到景区！我是您的智能导游小灵，很高兴为您服务！😊",
                "你好呀！欢迎光临！有什么我可以帮您的吗？🌟",
                "您好！欢迎来到我们美丽的景区，祝您游览愉快！🎉"
            ]
            return {"reply": random.choice(replies), "emotion": "happy", "actions": ["speak", "wave"]}

        # 介绍类
        if any(word in message for word in ["介绍", "景区", "有什么", "特色", "好玩"]):
            return {
                "reply": "我们景区拥有丰富的自然景观和人文景点！🏔️ 主要景点包括：古建筑群、自然生态区、文化展览馆等。每个景点都有独特的历史文化内涵，非常值得一看！建议您先游览主景区，再根据兴趣选择特色景点。需要我为您推荐具体的游览路线吗？😊",
                "emotion": "happy",
                "actions": ["speak", "gesture"]
            }

        # 路线推荐
        if any(word in message for word in ["路线", "怎么走", "导航", "方向", "推荐"]):
            return {
                "reply": "为您推荐以下游览路线：🗺️\n1️⃣ 经典路线（约2小时）：入口→主景区→文化馆→观景台\n2️⃣ 深度游路线（约4小时）：全景区覆盖，含所有特色景点\n3️⃣ 亲子路线（约3小时）：适合家庭游玩，互动项目丰富\n您对哪条路线感兴趣？我可以为您详细介绍！😊",
                "emotion": "happy",
                "actions": ["speak", "gesture"]
            }

        # 时间/开放
        if any(word in message for word in ["开放时间", "几点", "营业", "关门", "开门"]):
            return {
                "reply": "景区开放时间为每天 8:00-18:00 🕐\n建议您上午9点前到达，可以避开人流高峰，享受更好的游览体验！最后入园时间为17:00，请合理安排时间哦～😊",
                "emotion": "neutral",
                "actions": ["speak"]
            }

        # 门票
        if any(word in message for word in ["门票", "价格", "多少钱", "收费", "票价"]):
            return {
                "reply": "景区门票信息如下：🎫\n成人票：XX元/人\n学生票：XX元/人（需出示学生证）\n老人票：XX元/人（65岁以上）\n团体票：XX元/人（10人以上）\n具体价格请以景区公告为准，建议提前在官方平台购票哦！😊",
                "emotion": "neutral",
                "actions": ["speak"]
            }

        # 餐饮
        if any(word in message for word in ["吃", "餐厅", "美食", "饭", "小吃"]):
            return {
                "reply": "景区内设有多个餐饮服务点：🍽️\n1️⃣ 主景区餐厅：提供中式套餐和快餐\n2️⃣ 特色小吃街：汇集各地风味小吃\n3️⃣ 茶歇区：提供饮品和点心\n推荐品尝本地特色美食，味道非常不错哦！😋",
                "emotion": "happy",
                "actions": ["speak", "gesture"]
            }

        # 停车场
        if any(word in message for word in ["停车", "停车场", "车位"]):
            return {
                "reply": "景区设有大型停车场，可容纳500辆车同时停放 🚗\n收费标准：小型车XX元/次，大型车XX元/次\n停车场位于景区入口处，有清晰的指示牌引导。节假日车位紧张，建议您尽量选择公共交通出行哦！😊",
                "emotion": "neutral",
                "actions": ["speak"]
            }

        # 卫生间
        if any(word in message for word in ["卫生间", "厕所", "洗手间"]):
            return {
                "reply": "景区内卫生间分布如下：🚻\n1️⃣ 入口处游客中心\n2️⃣ 主景区中部\n3️⃣ 文化馆旁\n4️⃣ 观景台附近\n每隔500米设有指示牌，方便您快速找到！😊",
                "emotion": "neutral",
                "actions": ["speak"]
            }

        # 天气
        if any(word in message for word in ["天气", "下雨", "温度", "气候"]):
            return {
                "reply": "景区地处温带季风气候区，四季分明 🌤️\n春季温暖宜人，夏季凉爽，秋季天高气爽，冬季银装素裹。建议您出行前查看天气预报，根据天气情况准备合适的衣物。雨天景区提供免费雨伞借用服务哦！☂️",
                "emotion": "neutral",
                "actions": ["speak"]
            }

        # 拍照
        if any(word in message for word in ["拍照", "摄影", "照相", "打卡"]):
            return {
                "reply": "景区内设有多处最佳拍照点，非常出片！📸\n推荐打卡点：\n1️⃣ 主景区观景台 - 全景拍摄\n2️⃣ 古建筑群 - 人文摄影\n3️⃣ 自然生态区 - 风景大片\n4️⃣ 特色文化墙 - 创意打卡\n记得带上相机，留下美好回忆！🌟",
                "emotion": "happy",
                "actions": ["speak", "gesture"]
            }

        # 感谢
        if any(word in message for word in ["谢谢", "感谢", "thank"]):
            return {
                "reply": "不客气！很高兴能为您服务！😊 如果还有其他问题，随时可以问我哦～祝您在景区度过愉快的时光！🌟",
                "emotion": "happy",
                "actions": ["speak", "smile"]
            }

        # 默认回复
        default_replies = [
            f"感谢您的提问！关于「{message[:20]}」的问题，我建议您可以先参观主景区，那里有详细的介绍和导览服务。如果需要更具体的信息，欢迎继续问我哦！😊",
            f"您问到了「{message[:20]}」，这是个很好的问题！让我为您详细介绍一下～我们景区在这方面有丰富的资源和特色，建议您实地体验一下会更棒！🌟",
            f"关于「{message[:20]}」，我为您找到以下信息：我们景区一直致力于为游客提供优质的服务体验，如果您需要更详细的解答，建议咨询景区游客服务中心哦！😊"
        ]

        return {"reply": random.choice(default_replies), "emotion": "neutral", "actions": ["speak"]}

    def _detect_emotion(self, message: str, reply: str) -> str:
        """检测对话情感"""
        positive_words = ["谢谢", "好", "棒", "喜欢", "开心", "赞", "美", "漂亮", "感谢", "满意"]
        negative_words = ["差", "不好", "失望", "生气", "烦", "差劲", "无聊", "没意思", "退钱"]

        # 检测用户消息情感
        for word in negative_words:
            if word in message:
                return "sad"

        for word in positive_words:
            if word in message:
                return "happy"

        return "neutral"

    async def analyze_sentiment(self, texts: List[str]) -> Dict:
        """批量情感分析"""
        positive = 0
        negative = 0
        neutral = 0

        positive_words = ["好", "棒", "喜欢", "开心", "赞", "美", "漂亮", "感谢", "满意", "不错", "值得"]
        negative_words = ["差", "不好", "失望", "生气", "烦", "差劲", "无聊", "没意思", "太差", "糟糕"]

        for text in texts:
            pos_count = sum(1 for w in positive_words if w in text)
            neg_count = sum(1 for w in negative_words if w in text)

            if pos_count > neg_count:
                positive += 1
            elif neg_count > pos_count:
                negative += 1
            else:
                neutral += 1

        total = len(texts) if texts else 1
        return {
            "positive": positive,
            "neutral": neutral,
            "negative": negative,
            "positive_ratio": round(positive / total, 2),
            "neutral_ratio": round(neutral / total, 2),
            "negative_ratio": round(negative / total, 2)
        }


# 全局单例
ai_service = AIService()
