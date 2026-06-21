"""
知识库API - 文档管理、搜索、导入
"""
import os
import logging
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db, KnowledgeDocument
from app.services.knowledge_service import knowledge_service
from app.services.scenic_importer import scenic_importer
from app.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()


# ==================== 数据模型 ====================

class DocumentCreate(BaseModel):
    title: str
    content: str
    category: str = "general"
    tags: Optional[List[str]] = None
    source: str = ""


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


# ==================== API端点 ====================

@router.get("/documents", summary="获取文档列表")
async def get_documents(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取知识库文档列表"""
    docs = await knowledge_service.get_all_documents(category)
    return {"documents": docs, "total": len(docs)}


@router.get("/documents/{doc_id}", summary="获取文档详情")
async def get_document_detail(doc_id: int, db: Session = Depends(get_db)):
    """获取文档详情"""
    doc = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.id == doc_id,
        KnowledgeDocument.is_active == True
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    return {
        "id": doc.id,
        "title": doc.title,
        "content": doc.content,
        "category": doc.category,
        "tags": doc.tags or [],
        "source": doc.source,
        "file_type": doc.file_type,
        "created_at": doc.created_at.isoformat() if doc.created_at else "",
        "updated_at": doc.updated_at.isoformat() if doc.updated_at else ""
    }


@router.post("/documents", summary="添加文档")
async def add_document(
    data: DocumentCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """添加知识文档"""
    result = await knowledge_service.add_document(
        title=data.title,
        content=data.content,
        category=data.category,
        tags=data.tags or [],
        source=data.source
    )
    return {"success": True, "document": result}


@router.post("/documents/upload", summary="上传文档文件")
async def upload_document(
    file: UploadFile = File(...),
    category: str = "general",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """上传文档文件（支持txt, pdf, docx）"""
    # 保存上传文件
    from app.config import UPLOAD_DIR
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # 提取文本内容
    text = scenic_importer.extract_text(file_path)
    if not text.strip():
        raise HTTPException(status_code=400, detail="无法从文件中提取文本内容")

    # 添加到知识库
    title = os.path.splitext(file.filename)[0]
    result = await knowledge_service.add_document(
        title=title,
        content=text,
        category=category,
        tags=[os.path.splitext(file.filename)[1].lstrip('.')],
        source=file.filename
    )

    return {"success": True, "document": result}


@router.put("/documents/{doc_id}", summary="更新文档")
async def update_document(
    doc_id: int,
    data: DocumentUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新知识文档"""
    doc = db.query(KnowledgeDocument).filter(
        KnowledgeDocument.id == doc_id,
        KnowledgeDocument.is_active == True
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    update_data = {k: v for k, v in data.dict().items() if v is not None}
    for key, value in update_data.items():
        setattr(doc, key, value)

    db.commit()
    return {"success": True, "message": "文档更新成功"}


@router.delete("/documents/{doc_id}", summary="删除文档")
async def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除知识文档（软删除）"""
    success = await knowledge_service.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="文档不存在")
    return {"success": True, "message": "文档已删除"}


@router.post("/search", summary="搜索知识库")
async def search_knowledge(data: SearchRequest):
    """搜索知识库"""
    results = await knowledge_service.search(data.query, data.top_k)
    return {
        "results": results,
        "total": len(results),
        "query": data.query
    }


@router.post("/import", summary="导入景区资料")
async def import_scenic_data(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """从示范景区资料包导入数据到知识库"""
    result = await scenic_importer.import_all_files()
    return result


@router.get("/import/status", summary="查看可导入的景区资料")
async def get_import_status():
    """查看可导入的景区资料文件列表"""
    files = scenic_importer.list_available_files()
    return {
        "available_files": files,
        "count": len(files),
        "data_dir": str(scenic_importer.scenic_data_dir)
    }
