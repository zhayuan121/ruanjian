"""
景区数据导入服务 - 从示范景区资料包导入知识库
支持导入 docx, xlsx, txt 格式的景区资料
"""
import os
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path

from app.database import SessionLocal, KnowledgeDocument, KnowledgeChunk, ScenicSpot
from app.services.knowledge_service import knowledge_service

logger = logging.getLogger(__name__)


class ScenicDataImporter:
    """景区数据导入器"""

    def __init__(self):
        # 尝试多个可能的路径
        possible_paths = [
            Path("d:/system/scenic_data/示范景区公开资料包"),
            Path(__file__).resolve().parent.parent.parent.parent.parent / "scenic_data" / "示范景区公开资料包",
            Path(__file__).resolve().parent.parent.parent.parent / "scenic_data" / "示范景区公开资料包",
        ]
        self.scenic_data_dir = None
        for p in possible_paths:
            if p.exists():
                self.scenic_data_dir = p
                break
        if not self.scenic_data_dir:
            self.scenic_data_dir = possible_paths[0]  # 默认使用第一个

    def list_available_files(self) -> List[Dict]:
        """列出可导入的景区资料文件"""
        if not self.scenic_data_dir.exists():
            logger.warning(f"景区资料目录不存在: {self.scenic_data_dir}")
            return []

        files = []
        for f in self.scenic_data_dir.iterdir():
            if f.is_file() and f.suffix in ['.docx', '.xlsx', '.txt', '.md', '.pdf']:
                files.append({
                    "name": f.name,
                    "path": str(f),
                    "size": f.stat().st_size,
                    "suffix": f.suffix
                })
        return files

    def extract_text_from_docx(self, file_path: str) -> str:
        """从docx文件提取文本"""
        try:
            from docx import Document
            doc = Document(file_path)
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text.strip())
            # 也提取表格内容
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        text_parts.append(row_text)
            return "\n".join(text_parts)
        except ImportError:
            logger.warning("python-docx 未安装，无法解析docx文件")
            return ""
        except Exception as e:
            logger.error(f"解析docx文件失败 {file_path}: {e}")
            return ""

    def extract_text_from_xlsx(self, file_path: str) -> str:
        """从xlsx文件提取文本"""
        try:
            import openpyxl
            wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
            text_parts = []
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                text_parts.append(f"\n=== 工作表: {sheet_name} ===")
                for row in ws.iter_rows(values_only=True):
                    row_text = " | ".join(str(cell) for cell in row if cell is not None)
                    if row_text.strip():
                        text_parts.append(row_text)
            return "\n".join(text_parts)
        except ImportError:
            logger.warning("openpyxl 未安装，无法解析xlsx文件")
            return ""
        except Exception as e:
            logger.error(f"解析xlsx文件失败 {file_path}: {e}")
            return ""

    def extract_text_from_txt(self, file_path: str) -> str:
        """从txt文件提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='gbk') as f:
                    return f.read()
            except Exception as e:
                logger.error(f"解析txt文件失败 {file_path}: {e}")
                return ""

    def extract_text(self, file_path: str) -> str:
        """根据文件类型提取文本"""
        suffix = Path(file_path).suffix.lower()
        if suffix == '.docx':
            return self.extract_text_from_docx(file_path)
        elif suffix == '.xlsx':
            return self.extract_text_from_xlsx(file_path)
        elif suffix in ['.txt', '.md']:
            return self.extract_text_from_txt(file_path)
        else:
            logger.warning(f"不支持的文件类型: {suffix}")
            return ""

    def parse_scenic_spots_from_docx(self, file_path: str) -> List[Dict]:
        """从docx文件的表格中解析景点信息"""
        spots = []
        try:
            from docx import Document
            doc = Document(file_path)
            for table in doc.tables:
                rows = list(table.rows)
                if len(rows) < 2:
                    continue
                # 第一行是表头，跳过
                for row in rows[1:]:
                    cells = [cell.text.strip() for cell in row.cells]
                    if len(cells) >= 11:
                        spot = {
                            "name": cells[2],  # 景点名称
                            "description": cells[7][:2000],  # 详细介绍
                            "category": "scenic",
                            "address": cells[3],  # 具体位置
                            "opening_hours": cells[9],  # 演艺/开放信息
                            "tags": ["景区景点", cells[0]],  # 景区名称作为标签
                            "latitude": None,
                            "longitude": None
                        }
                        spots.append(spot)
                        logger.info(f"解析景点: {spot['name']}")
        except ImportError:
            logger.warning("python-docx 未安装，无法解析docx文件中的表格")
        except Exception as e:
            logger.error(f"解析docx表格失败 {file_path}: {e}")
        return spots

    def parse_scenic_spots(self, text: str, file_path: str = "") -> List[Dict]:
        """从文本或docx表格中解析景点信息"""
        # 优先从docx表格解析
        if file_path and file_path.endswith('.docx'):
            spots = self.parse_scenic_spots_from_docx(file_path)
            if spots:
                return spots

        # 降级：从文本中解析
        spots = []
        lines = text.split('\n')
        current_spot = None

        spot_keywords = ["景点", "景区", "公园", "寺", "庙", "塔", "山", "湖", "园",
                         "馆", "桥", "洞", "泉", "瀑", "峰", "谷", "岛", "湾"]

        for line in lines:
            line = line.strip()
            if not line:
                continue

            for keyword in spot_keywords:
                if keyword in line and len(line) < 50:
                    if current_spot:
                        spots.append(current_spot)
                    current_spot = {
                        "name": line,
                        "description": "",
                        "category": "general"
                    }
                    break
            else:
                if current_spot:
                    if current_spot["description"]:
                        current_spot["description"] += "\n" + line
                    else:
                        current_spot["description"] = line

        if current_spot:
            spots.append(current_spot)

        return spots

    async def import_all_files(self) -> Dict:
        """导入所有景区资料文件到知识库"""
        files = self.list_available_files()
        if not files:
            return {"success": False, "message": "未找到景区资料文件", "imported": 0}

        results = {"success": True, "imported": 0, "failed": 0, "details": []}

        for file_info in files:
            try:
                text = self.extract_text(file_info["path"])
                if not text.strip():
                    results["failed"] += 1
                    results["details"].append({
                        "file": file_info["name"],
                        "status": "failed",
                        "reason": "无法提取文本内容"
                    })
                    continue

                # 导入到知识库
                title = Path(file_info["name"]).stem
                doc_result = await knowledge_service.add_document(
                    title=title,
                    content=text,
                    category="scenic",
                    tags=["景区资料", file_info["suffix"].lstrip('.')],
                    source=file_info["name"]
                )

                # 解析景点信息（传入文件路径以支持docx表格解析）
                spots = self.parse_scenic_spots(text, file_info["path"])
                if spots:
                    await self._save_scenic_spots(spots)

                results["imported"] += 1
                results["details"].append({
                    "file": file_info["name"],
                    "status": "success",
                    "chunks": doc_result.get("chunks", 0),
                    "spots_found": len(spots)
                })
                logger.info(f"导入成功: {file_info['name']}, {doc_result.get('chunks', 0)}个文本块, {len(spots)}个景点")

            except Exception as e:
                results["failed"] += 1
                results["details"].append({
                    "file": file_info["name"],
                    "status": "failed",
                    "reason": str(e)
                })
                logger.error(f"导入失败 {file_info['name']}: {e}")

        return results

    async def _save_scenic_spots(self, spots: List[Dict]):
        """保存解析出的景点信息到数据库"""
        db = SessionLocal()
        try:
            for spot_data in spots:
                existing = db.query(ScenicSpot).filter(
                    ScenicSpot.name == spot_data["name"]
                ).first()
                if not existing:
                    spot = ScenicSpot(
                        name=spot_data["name"],
                        description=spot_data["description"][:2000] if spot_data["description"] else "",
                        category=spot_data.get("category", "general"),
                        address=spot_data.get("address", ""),
                        opening_hours=spot_data.get("opening_hours", ""),
                        tags=spot_data.get("tags", [])
                    )
                    db.add(spot)
            db.commit()
            logger.info(f"已保存 {len(spots)} 个景点信息")
        except Exception as e:
            db.rollback()
            logger.error(f"保存景点信息失败: {e}")
        finally:
            db.close()

    async def import_single_file(self, file_path: str) -> Dict:
        """导入单个文件"""
        if not os.path.exists(file_path):
            return {"success": False, "message": "文件不存在"}

        text = self.extract_text(file_path)
        if not text.strip():
            return {"success": False, "message": "无法提取文本内容"}

        title = Path(file_path).stem
        doc_result = await knowledge_service.add_document(
            title=title,
            content=text,
            category="scenic",
            tags=["景区资料"],
            source=Path(file_path).name
        )

        spots = self.parse_scenic_spots(text)
        if spots:
            await self._save_scenic_spots(spots)

        return {
            "success": True,
            "title": title,
            "chunks": doc_result.get("chunks", 0),
            "spots_found": len(spots)
        }


# 全局单例
scenic_importer = ScenicDataImporter()
