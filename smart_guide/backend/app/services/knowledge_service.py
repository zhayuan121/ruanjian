"""
知识库服务 - RAG检索增强生成
支持文本分块、向量检索、语义搜索
"""
import json
import hashlib
import logging
from typing import List, Dict, Optional
from datetime import datetime

from app.database import SessionLocal, KnowledgeDocument, KnowledgeChunk
from app.config import KNOWLEDGE_CONFIG

logger = logging.getLogger(__name__)


class KnowledgeService:
    """知识库服务"""

    def __init__(self):
        self.cache = {}
        self.cache_ttl = KNOWLEDGE_CONFIG["cache_ttl"]

    def _chunk_text(self, text: str) -> List[str]:
        """将文本分块"""
        chunk_size = KNOWLEDGE_CONFIG["chunk_size"]
        chunk_overlap = KNOWLEDGE_CONFIG["chunk_overlap"]

        if not text:
            return []

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = min(start + chunk_size, text_len)

            # 尽量在句号处断开
            if end < text_len:
                # 从后往前找句号
                for sep in ['。', '！', '？', '\n', '.', '!', '?']:
                    last_sep = text.rfind(sep, start, end)
                    if last_sep > start:
                        end = last_sep + 1
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - chunk_overlap if end < text_len else text_len

        return chunks

    def _compute_similarity(self, query: str, text: str) -> float:
        """计算文本相似度（基于关键词匹配）"""
        if not query or not text:
            return 0.0

        query_lower = query.lower()
        text_lower = text.lower()

        # 简单的关键词匹配
        query_words = set(query_lower.split())
        text_words = set(text_lower.split())

        if not query_words:
            return 0.0

        intersection = query_words & text_words
        if not intersection:
            return 0.0

        # Jaccard相似度
        jaccard = len(intersection) / len(query_words | text_words)

        # 额外加分：完整匹配
        bonus = 0
        if query_lower in text_lower:
            bonus = 0.3

        return min(jaccard + bonus, 1.0)

    async def add_document(self, title: str, content: str, category: str = "general",
                           tags: List[str] = None, source: str = "") -> Dict:
        """添加文档到知识库"""
        db = SessionLocal()
        try:
            # 创建文档
            doc = KnowledgeDocument(
                title=title,
                content=content,
                category=category,
                tags=tags or [],
                source=source,
                file_type="text"
            )
            db.add(doc)
            db.flush()

            # 分块
            chunks = self._chunk_text(content)
            chunk_objs = []
            for i, chunk_text in enumerate(chunks):
                chunk = KnowledgeChunk(
                    document_id=doc.id,
                    content=chunk_text,
                    chunk_index=i
                )
                db.add(chunk)
                chunk_objs.append(chunk)

            db.commit()
            db.refresh(doc)

            logger.info(f"添加文档成功: {title}, {len(chunks)}个文本块")

            return {
                "id": doc.id,
                "title": doc.title,
                "category": doc.category,
                "chunks": len(chunks),
                "created_at": doc.created_at.isoformat() if doc.created_at else ""
            }

        except Exception as e:
            db.rollback()
            logger.error(f"添加文档失败: {e}")
            raise
        finally:
            db.close()

    async def delete_document(self, doc_id: int) -> bool:
        """删除文档（软删除）"""
        db = SessionLocal()
        try:
            doc = db.query(KnowledgeDocument).filter(
                KnowledgeDocument.id == doc_id,
                KnowledgeDocument.is_active == True
            ).first()

            if not doc:
                return False

            doc.is_active = False
            db.commit()
            logger.info(f"删除文档: {doc.title} (ID: {doc_id})")
            return True

        except Exception as e:
            db.rollback()
            logger.error(f"删除文档失败: {e}")
            return False
        finally:
            db.close()

    async def get_all_documents(self, category: Optional[str] = None) -> List[Dict]:
        """获取所有文档"""
        db = SessionLocal()
        try:
            query = db.query(KnowledgeDocument).filter(
                KnowledgeDocument.is_active == True
            )

            if category:
                query = query.filter(KnowledgeDocument.category == category)

            docs = query.order_by(KnowledgeDocument.updated_at.desc()).all()

            return [
                {
                    "id": doc.id,
                    "title": doc.title,
                    "category": doc.category,
                    "tags": doc.tags or [],
                    "source": doc.source,
                    "file_type": doc.file_type,
                    "created_at": doc.created_at.isoformat() if doc.created_at else "",
                    "updated_at": doc.updated_at.isoformat() if doc.updated_at else ""
                }
                for doc in docs
            ]

        finally:
            db.close()

    async def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """搜索知识库"""
        db = SessionLocal()
        try:
            # 检查缓存
            cache_key = hashlib.md5(f"{query}:{top_k}".encode()).hexdigest()
            if cache_key in self.cache:
                cached = self.cache[cache_key]
                if (datetime.utcnow() - cached["time"]).seconds < self.cache_ttl:
                    return cached["results"]

            # 获取所有活跃的文本块
            chunks = db.query(KnowledgeChunk).join(
                KnowledgeDocument,
                KnowledgeChunk.document_id == KnowledgeDocument.id
            ).filter(
                KnowledgeDocument.is_active == True
            ).all()

            # 计算相似度
            scored_chunks = []
            for chunk in chunks:
                score = self._compute_similarity(query, chunk.content)
                if score > 0.1:  # 相似度阈值
                    doc = db.query(KnowledgeDocument).filter(
                        KnowledgeDocument.id == chunk.document_id
                    ).first()

                    scored_chunks.append({
                        "id": chunk.id,
                        "content": chunk.content[:500],
                        "score": round(score, 3),
                        "document_id": chunk.document_id,
                        "document_title": doc.title if doc else "",
                        "document_category": doc.category if doc else ""
                    })

            # 按相似度排序
            scored_chunks.sort(key=lambda x: x["score"], reverse=True)
            results = scored_chunks[:top_k]

            # 更新缓存
            self.cache[cache_key] = {
                "results": results,
                "time": datetime.utcnow()
            }

            return results

        finally:
            db.close()

    async def get_context(self, query: str) -> str:
        """获取查询相关的知识库上下文"""
        results = await self.search(query, KNOWLEDGE_CONFIG["top_k"])

        if not results:
            return ""

        # 构建上下文
        context_parts = []
        for r in results:
            context_parts.append(f"[{r['document_title']}]: {r['content']}")

        return "\n\n".join(context_parts)


# 全局单例
knowledge_service = KnowledgeService()
