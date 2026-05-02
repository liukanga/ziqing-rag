from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import shutil
import os
from pathlib import Path
from typing import List, Optional

from rag_core import RAGSystem
from config import settings, logger

# 初始化应用
app = FastAPI(
    title="简易RAG系统API",
    description="基于Ubuntu 24.04的轻量级RAG系统",
    version="1.0.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化RAG系统
rag_system = RAGSystem()

# 确保上传目录存在
UPLOAD_DIR = Path("./data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "message": "简易RAG系统API",
        "version": "1.0.0",
        "endpoints": {
            "/docs": "API文档",
            "/upload": "上传文档",
            "/query": "查询",
            "/clear": "清空数据库",
            "/status": "系统状态"
        }
    }


@app.get("/status")
async def get_status():
    """获取系统状态"""
    return {
        "status": "running",
        "host": settings.rag_host,
        "port": settings.rag_port,
        "embedding_model": settings.embedding_model,
        "vector_db": "ChromaDB",
        "upload_dir": str(UPLOAD_DIR.absolute())
    }


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """上传并处理文档"""
    try:
        # 检查文件类型
        allowed_extensions = {'.pdf', '.txt', '.md', '.docx'}
        file_ext = Path(file.filename).suffix.lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。支持的类型: {', '.join(allowed_extensions)}"
            )
        
        # 保存文件
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"文件已上传: {file.filename}")
        
        # 处理文档
        result = rag_system.ingest_document(str(file_path))
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return {
            "success": True,
            "message": "文档处理成功",
            "data": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传失败: {e}")
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@app.post("/query")
async def query_document(question: str, k: Optional[int] = None):
    """查询文档"""
    try:
        if not question or len(question.strip()) == 0:
            raise HTTPException(status_code=400, detail="问题不能为空")
        
        result = rag_system.query(question.strip(), k)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return {
            "success": True,
            "data": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@app.post("/clear")
async def clear_database(file_path: Optional[str] = None):
    """清空数据库"""
    try:
        result = rag_system.clear_database(file_path)
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result["error"])
        
        return {
            "success": True,
            "message": result["message"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"清空数据库失败: {e}")
        raise HTTPException(status_code=500, detail=f"清空失败: {str(e)}")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "service": "rag-system"}


if __name__ == "__main__":
    logger.info(f"启动RAG系统服务，地址: {settings.rag_host}:{settings.rag_port}")
    uvicorn.run(
        app,
        host=settings.rag_host,
        port=settings.rag_port,
        workers=settings.workers
    )