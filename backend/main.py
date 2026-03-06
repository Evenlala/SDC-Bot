# -*- coding: utf-8 -*-
"""
SFC-Bot 后端主入口（增强版）
支持：文件/文件夹上传、Excel/PDF/Word 分析、AI 智能问答
"""
import os
import shutil
import zipfile
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from loguru import logger

# 加载环境变量
load_dotenv()

from config import (
    UPLOAD_DIR, LOG_DIR, ALLOWED_EXTENSIONS, 
    MAX_FILE_SIZE, API_PREFIX, CORS_ORIGINS
)
from utils.logger import setup_logger
from services.file_analyzer import FileAnalyzer
from services.ai_service import AIService
from services.knowledge_base import get_knowledge_base
from services.knowledge_base_enhanced import search_enhanced, get_context_enhanced
from services.tag_service import get_tag_service, TagService

# ==================== 初始化日志 ====================
setup_logger(LOG_DIR)
logger.info("SFC-Bot 后端服务启动中...（增强版）")

# ==================== 创建 FastAPI 应用 ====================
app = FastAPI(
    title="SFC-Bot API",
    description="AI 文件分析工具 - 支持文件/文件夹上传、Excel/PDF/Word 分析、智能问答",
    version="1.2.0",
    docs_url=f"{API_PREFIX}/docs",
    redoc_url=f"{API_PREFIX}/redoc"
)

# ==================== CORS 配置 ====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== 初始化服务 ====================
file_analyzer = FileAnalyzer()
ai_service = AIService(api_key=os.getenv("DASHSCOPE_API_KEY"))
knowledge_base = get_knowledge_base()
tag_service = get_tag_service()

# ==================== 数据模型 ====================
class ChatRequest(BaseModel):
    message: str
    context: Optional[List[dict]] = None

class AnalysisRequest(BaseModel):
    content: str
    question: Optional[str] = ""

class KnowledgeBaseQuery(BaseModel):
    question: str
    top_k: Optional[int] = 5

class TagSearchRequest(BaseModel):
    tags: List[str]
    match_all: Optional[bool] = False

class TagAddRequest(BaseModel):
    file_id: str
    tags: List[str]

# ==================== API 路由 ====================

@app.get("/")
async def root():
    return {
        "service": "SFC-Bot API",
        "version": "1.3.0",
        "status": "running",
        "ai_enabled": ai_service.initialized,
        "features": ["文件上传", "文件夹上传", "Excel/PDF/Word 分析", "AI 智能问答", "知识库检索"],
        "docs": f"{API_PREFIX}/docs"
    }

@app.get(f"{API_PREFIX}/health")
async def health_check():
    return {"status": "healthy"}

@app.post(f"{API_PREFIX}/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传单个文件"""
    logger.info(f"收到文件上传请求：{file.filename}")
    
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型：{file_ext}"
        )
    
    try:
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"文件保存成功：{file_path}")
        
        analysis_result = file_analyzer.analyze_file(str(file_path))
        
        # 添加到知识库（如果有内容）
        kb_result = None
        tag_result = None
        if "content" in analysis_result and analysis_result.get("content"):
            try:
                file_id = f"{file.filename}_{file_path.stat().st_mtime}"
                kb_result = knowledge_base.add_file(
                    file_id=file_id,
                    filename=file.filename,
                    content=analysis_result["content"],
                    metadata={"path": str(file_path), "size": analysis_result.get("size_bytes", 0)}
                )
                logger.info(f"文件已添加到知识库：{file.filename}")
                
                # 自动提取标签
                tag_result = tag_service.add_file_tags(
                    file_id=file_id,
                    filename=file.filename,
                    content=analysis_result["content"]
                )
                logger.info(f"文件标签提取成功：{file.filename}")
            except Exception as e:
                logger.warning(f"添加到知识库失败：{str(e)}")
        
        return {
            "success": True,
            "message": "文件上传成功",
            "filename": file.filename,
            "path": str(file_path),
            "analysis": analysis_result,
            "knowledge_base": kb_result,
            "tags": tag_result
        }
        
    except Exception as e:
        logger.error(f"文件上传失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"上传失败：{str(e)}")

@app.post(f"{API_PREFIX}/upload-folder")
async def upload_folder(files: List[UploadFile] = File(...), folder_name: str = Form(...)):
    """上传文件夹"""
    logger.info(f"收到文件夹上传请求：{folder_name}, 文件数：{len(files)}")
    
    try:
        folder_path = UPLOAD_DIR / folder_name
        folder_path.mkdir(exist_ok=True)
        
        results = []
        errors = []
        
        for file in files:
            try:
                file_ext = Path(file.filename).suffix.lower()
                if file_ext not in ALLOWED_EXTENSIONS:
                    errors.append({"filename": file.filename, "error": "不支持的类型"})
                    continue
                
                file_path = folder_path / file.filename
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                analysis = file_analyzer.analyze_file(str(file_path))
                results.append({
                    "filename": file.filename,
                    "path": str(file_path),
                    "analysis": analysis
                })
                
            except Exception as e:
                errors.append({"filename": file.filename, "error": str(e)})
        
        folder_analysis = file_analyzer.analyze_directory(str(folder_path))
        
        # 批量添加到知识库
        kb_added = 0
        for result in results:
            if "content" in result.get("analysis", {}) and result["analysis"]["content"]:
                try:
                    file_id = f"{result['filename']}_{Path(result['path']).stat().st_mtime}"
                    knowledge_base.add_file(
                        file_id=file_id,
                        filename=result["filename"],
                        content=result["analysis"]["content"],
                        metadata={"path": result["path"]}
                    )
                    kb_added += 1
                except Exception as e:
                    logger.warning(f"添加到知识库失败 {result['filename']}: {str(e)}")
        
        return {
            "success": True,
            "folder_name": folder_name,
            "folder_path": str(folder_path),
            "uploaded": len(results),
            "errors": len(errors),
            "results": results,
            "folder_analysis": folder_analysis,
            "knowledge_base_added": kb_added,
            "error_details": errors
        }
        
    except Exception as e:
        logger.error(f"文件夹上传失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"上传失败：{str(e)}")

@app.post(f"{API_PREFIX}/upload-zip")
async def upload_zip(file: UploadFile = File(...)):
    """上传 ZIP 压缩包"""
    logger.info(f"收到 ZIP 上传请求：{file.filename}")
    
    file_ext = Path(file.filename).suffix.lower()
    if file_ext != '.zip':
        raise HTTPException(status_code=400, detail="请上传 ZIP 格式文件")
    
    try:
        zip_path = UPLOAD_DIR / file.filename
        with open(zip_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        extract_dir = UPLOAD_DIR / f"_extracted_{Path(file.filename).stem}"
        extract_dir.mkdir(exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        folder_analysis = file_analyzer.analyze_directory(str(extract_dir))
        
        return {
            "success": True,
            "message": "ZIP 文件解压成功",
            "extract_dir": str(extract_dir),
            "analysis": folder_analysis
        }
        
    except Exception as e:
        logger.error(f"ZIP 上传失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"上传失败：{str(e)}")

@app.post(f"{API_PREFIX}/upload-directory")
async def upload_directory(files: List[UploadFile] = File(...)):
    """批量上传文件"""
    logger.info(f"收到批量上传请求，文件数：{len(files)}")
    
    results = []
    errors = []
    
    for file in files:
        try:
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in ALLOWED_EXTENSIONS:
                errors.append({"filename": file.filename, "error": "不支持的类型"})
                continue
            
            file_path = UPLOAD_DIR / file.filename
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            analysis = file_analyzer.analyze_file(str(file_path))
            results.append({
                "filename": file.filename,
                "analysis": analysis
            })
            
        except Exception as e:
            errors.append({"filename": file.filename, "error": str(e)})
    
    return {
        "success": True,
        "uploaded": len(results),
        "errors": len(errors),
        "results": results,
        "error_details": errors
    }

@app.post(f"{API_PREFIX}/analyze")
async def analyze_content(request: AnalysisRequest):
    """分析内容（AI 驱动）"""
    logger.info(f"收到内容分析请求，长度：{len(request.content)}")
    
    try:
        result = await ai_service.analyze_content(
            content=request.content,
            question=request.question
        )
        
        return {"success": True, "data": result}
        
    except Exception as e:
        logger.error(f"内容分析失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"分析失败：{str(e)}")

@app.post(f"{API_PREFIX}/chat")
async def chat(request: ChatRequest):
    """AI 聊天"""
    logger.info(f"收到聊天请求")
    
    try:
        result = await ai_service.chat(
            message=request.message,
            context=request.context
        )
        
        return {"success": True, "data": result}
        
    except Exception as e:
        logger.error(f"聊天失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"聊天失败：{str(e)}")

@app.post(f"{API_PREFIX}/knowledge-base/query")
async def query_knowledge_base(request: KnowledgeBaseQuery):
    """
    基于知识库回答问题
    
    从已上传的文件中检索相关信息，生成精准答案
    """
    logger.info(f"收到知识库查询：{request.question}")
    
    try:
        result = await ai_service.answer_from_knowledge_base(question=request.question)
        
        return {"success": True, "data": result}
        
    except Exception as e:
        logger.error(f"知识库查询失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"查询失败：{str(e)}")

@app.get(f"{API_PREFIX}/knowledge-base/search")
async def search_knowledge_base(q: str, top_k: int = 5):
    """
    搜索知识库（返回匹配的文本块）
    
    q: 搜索关键词
    top_k: 返回结果数量
    """
    try:
        results = knowledge_base.search(query=q, top_k=top_k)
        return {"success": True, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"知识库搜索失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败：{str(e)}")

@app.get(f"{API_PREFIX}/knowledge-base/search-enhanced")
async def search_knowledge_base_enhanced(q: str, top_k: int = 15):
    """
    增强版知识库搜索
    
    支持：
    - 同义词扩展
    - 文件名匹配
    - 年份匹配
    - 案件类型识别
    
    q: 搜索关键词
    top_k: 返回结果数量（默认15）
    """
    try:
        results = search_enhanced(knowledge_base, query=q, top_k=top_k)
        return {"success": True, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"增强版知识库搜索失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"搜索失败：{str(e)}")

@app.get(f"{API_PREFIX}/knowledge-base/stats")
async def get_knowledge_base_stats():
    """获取知识库统计信息"""
    try:
        stats = knowledge_base.get_stats()
        return {"success": True, "data": stats}
    except Exception as e:
        logger.error(f"获取知识库统计失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"获取统计失败：{str(e)}")

@app.delete(f"{API_PREFIX}/knowledge-base/clear")
async def clear_knowledge_base():
    """清空知识库"""
    try:
        knowledge_base.clear()
        return {"success": True, "message": "知识库已清空"}
    except Exception as e:
        logger.error(f"清空知识库失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"清空失败：{str(e)}")

@app.post(f"{API_PREFIX}/knowledge-base/reindex")
async def reindex_knowledge_base():
    """
    重新索引所有已上传的文件
    
    用于在系统重启后重建知识库索引
    """
    logger.info("开始重新索引知识库...")
    
    try:
        # 清空现有索引
        knowledge_base.clear()
        
        # 遍历上传目录
        reindexed = 0
        errors = []
        
        for file_path in UPLOAD_DIR.iterdir():
            if file_path.is_file() and not file_path.name.startswith('_'):
                try:
                    analysis = file_analyzer.analyze_file(str(file_path))
                    if "content" in analysis and analysis["content"]:
                        file_id = f"{file_path.name}_{file_path.stat().st_mtime}"
                        knowledge_base.add_file(
                            file_id=file_id,
                            filename=file_path.name,
                            content=analysis["content"],
                            metadata={"path": str(file_path)}
                        )
                        reindexed += 1
                except Exception as e:
                    errors.append({"file": file_path.name, "error": str(e)})
            elif file_path.is_dir() and not file_path.name.startswith('_'):
                # 处理文件夹
                for subfile in file_path.rglob('*'):
                    if subfile.is_file():
                        try:
                            analysis = file_analyzer.analyze_file(str(subfile))
                            if "content" in analysis and analysis["content"]:
                                file_id = f"{subfile.name}_{subfile.stat().st_mtime}"
                                knowledge_base.add_file(
                                    file_id=file_id,
                                    filename=str(subfile.relative_to(file_path)),
                                    content=analysis["content"],
                                    metadata={"path": str(subfile)}
                                )
                                reindexed += 1
                        except Exception as e:
                            errors.append({"file": str(subfile), "error": str(e)})
        
        logger.info(f"重新索引完成：{reindexed} 个文件")
        
        return {
            "success": True,
            "message": f"重新索引完成",
            "reindexed_files": reindexed,
            "errors": errors
        }
        
    except Exception as e:
        logger.error(f"重新索引失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"重新索引失败：{str(e)}")

@app.post(f"{API_PREFIX}/knowledge-base/build-embeddings")
async def build_embeddings_index(force: bool = False):
    """
    构建向量索引（语义搜索）
    
    使用本地模型为所有知识库内容创建向量索引
    构建完成后，搜索将同时使用 BM25 和向量相似度
    
    Query 参数:
    - force: 是否强制重建（默认 False）
    """
    from services.knowledge_base_v3 import get_knowledge_base_v3
    
    logger.info("开始构建向量索引...")
    
    try:
        kb_v3 = get_knowledge_base_v3()
        
        # 构建索引（同步）
        result = kb_v3.build_embeddings_index(force=force)
        
        logger.info(f"向量索引构建完成：{result}")
        
        return {
            "success": True,
            "message": "向量索引构建完成",
            "result": result
        }
        
    except Exception as e:
        logger.error(f"构建向量索引失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"构建失败：{str(e)}")

@app.get(f"{API_PREFIX}/files")
async def list_files():
    """列出已上传的文件"""
    files = []
    for file_path in UPLOAD_DIR.iterdir():
        if file_path.is_file() and not file_path.name.startswith('_'):
            files.append({
                "name": file_path.name,
                "size": file_path.stat().st_size,
                "created": file_path.stat().st_ctime
            })
        elif file_path.is_dir() and not file_path.name.startswith('_'):
            file_count = len(list(file_path.glob('*')))
            files.append({
                "name": file_path.name,
                "type": "folder",
                "file_count": file_count,
                "created": file_path.stat().st_ctime
            })
    
    return {"success": True, "count": len(files), "files": files}

@app.delete(f"{API_PREFIX}/files/{{filename}}")
async def delete_file(filename: str):
    """删除文件"""
    file_path = UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    try:
        # 从知识库中删除相关索引
        # 由于 file_id 格式为 "文件名_时间戳"，需要遍历查找匹配项
        file_ids_to_remove = []
        
        if file_path.is_dir():
            # 文件夹：删除所有以该文件夹名开头的索引（文件夹内的文件）
            folder_prefix = filename + "/"
            for file_id, file_data in knowledge_base.index.items():
                fname = file_data.get("filename", "")
                if fname == filename or fname.startswith(folder_prefix):
                    file_ids_to_remove.append(file_id)
        else:
            # 单个文件：精确匹配
            for file_id, file_data in knowledge_base.index.items():
                if file_data.get("filename") == filename:
                    file_ids_to_remove.append(file_id)
        
        # 执行删除
        for file_id in file_ids_to_remove:
            result = knowledge_base.remove_file(file_id)
            if result.get("success"):
                logger.info(f"已从知识库移除：{file_id}")
        
        # 删除文件系统中的文件
        if file_path.is_dir():
            shutil.rmtree(file_path)
        else:
            file_path.unlink()
        
        logger.info(f"删除成功：{filename}，清理知识库条目：{len(file_ids_to_remove)}")
        return {
            "success": True,
            "message": f"{filename} 已删除",
            "knowledge_base_cleaned": len(file_ids_to_remove)
        }
    except Exception as e:
        logger.error(f"删除失败：{str(e)}")
        raise HTTPException(status_code=500, detail=f"删除失败：{str(e)}")


# ==================== 标签管理 API ====================

@app.get(f"{API_PREFIX}/tags")
async def get_tags(category: Optional[str] = None):
    """获取所有标签或指定分类的标签"""
    return tag_service.get_all_tags(category)

@app.get(f"{API_PREFIX}/tags/suggest")
async def suggest_tags(query: str):
    """根据查询词推荐标签"""
    return {"suggestions": tag_service.get_tag_suggestions(query)}

@app.post(f"{API_PREFIX}/tags/search")
async def search_tags(request: TagSearchRequest):
    """按标签搜索文件"""
    results = tag_service.search_by_tags(request.tags, request.match_all)
    return {
        "count": len(results),
        "match_mode": "AND" if request.match_all else "OR",
        "results": results
    }

@app.get(f"{API_PREFIX}/tags/file/{{file_id:path}}")
async def get_file_tags(file_id: str):
    """获取指定文件的标签"""
    if file_id not in tag_service.tag_index["files"]:
        raise HTTPException(status_code=404, detail="文件标签不存在")
    
    file_data = tag_service.tag_index["files"][file_id]
    return {
        "file_id": file_id,
        "filename": file_data["filename"],
        "tags": file_data["tags"],
        "categorized_tags": file_data["categorized_tags"]
    }

@app.post(f"{API_PREFIX}/tags/file/{{file_id:path}}/add")
async def add_manual_tags(file_id: str, request: TagAddRequest):
    """为文件手动添加标签"""
    if file_id not in tag_service.tag_index["files"]:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    # 添加自定义标签（以 manual: 前缀）
    manual_tags = [f"manual:{tag}" for tag in request.tags]
    
    # 更新文件标签
    current_tags = tag_service.tag_index["files"][file_id].get("tags", [])
    updated_tags = list(set(current_tags + manual_tags))
    
    tag_service.tag_index["files"][file_id]["tags"] = updated_tags
    
    # 更新标签计数
    for tag in manual_tags:
        tag_service.tag_index["tag_counts"][tag] = tag_service.tag_index["tag_counts"].get(tag, 0) + 1
    
    tag_service._save_tags()
    
    return {
        "success": True,
        "file_id": file_id,
        "tags": updated_tags
    }

@app.delete(f"{API_PREFIX}/tags/file/{{file_id:path}}/remove/{{tag:path}}")
async def remove_file_tag(file_id: str, tag: str):
    """移除文件的指定标签"""
    if file_id not in tag_service.tag_index["files"]:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    file_data = tag_service.tag_index["files"][file_id]
    if tag in file_data["tags"]:
        file_data["tags"].remove(tag)
        
        # 更新计数
        if tag in tag_service.tag_index["tag_counts"]:
            tag_service.tag_index["tag_counts"][tag] -= 1
            if tag_service.tag_index["tag_counts"][tag] <= 0:
                del tag_service.tag_index["tag_counts"][tag]
        
        tag_service._save_tags()
        
        return {
            "success": True,
            "file_id": file_id,
            "removed_tag": tag,
            "remaining_tags": file_data["tags"]
        }
    
    raise HTTPException(status_code=404, detail="标签不存在")

# ==================== 启动事件 ====================
@app.on_event("startup")
async def startup_event():
    logger.info("SFC-Bot 后端服务已启动（增强版）")
    logger.info(f"AI 服务状态：{'已启用' if ai_service.initialized else '未配置 API 密钥'}")
    logger.info(f"上传目录：{UPLOAD_DIR}")
    logger.info(f"API 文档：http://localhost:8001{API_PREFIX}/docs")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("SFC-Bot 后端服务正在关闭...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
