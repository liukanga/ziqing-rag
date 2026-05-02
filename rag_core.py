import os
from typing import List, Dict, Any, Optional
import hashlib
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
    Docx2txtLoader
)
from langchain_core.documents import Document
from langchain.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from loguru import logger

from config import settings


class DocumentProcessor:
    """文档处理器"""
    
    SUPPORTED_EXTENSIONS = {
        '.pdf': PyPDFLoader,
        '.txt': TextLoader,
        '.md': UnstructuredMarkdownLoader,
        '.docx': Docx2txtLoader
    }
    
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""]
        )
    
    def load_document(self, file_path: str) -> List[Document]:
        """加载文档"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {ext}")
        
        try:
            loader_class = self.SUPPORTED_EXTENSIONS[ext]
            loader = loader_class(file_path)
            documents = loader.load()
            logger.info(f"成功加载文档: {file_path}, 共 {len(documents)} 页")
            return documents
        except Exception as e:
            logger.error(f"加载文档失败 {file_path}: {e}")
            raise
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """分割文档为chunk"""
        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"文档分割完成，共 {len(chunks)} 个chunk")
        return chunks
    
    def process_file(self, file_path: str) -> List[Document]:
        """处理单个文件"""
        documents = self.load_document(file_path)
        chunks = self.split_documents(documents)
        
        # 为每个chunk添加元数据
        for i, chunk in enumerate(chunks):
            chunk.metadata.update({
                "chunk_id": i,
                "file_name": os.path.basename(file_path),
                "file_path": file_path
            })
        
        return chunks


class VectorStoreManager:
    """向量存储管理器"""
    
    def __init__(self):
        # 使用轻量级嵌入模型
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={'device': 'cpu'},  # 使用CPU以节省内存
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # 确保存储目录存在
        os.makedirs(settings.chroma_persist_directory, exist_ok=True)
        
        # 初始化向量数据库
        self.vector_store = Chroma(
            persist_directory=settings.chroma_persist_directory,
            embedding_function=self.embeddings,
            collection_name="rag_documents"
        )
        logger.info(f"向量数据库初始化完成，路径: {settings.chroma_persist_directory}")
    
    def add_documents(self, documents: List[Document]) -> List[str]:
        """添加文档到向量数据库"""
        try:
            # 生成文档ID
            for doc in documents:
                content_hash = hashlib.md5(doc.page_content.encode()).hexdigest()
                doc.metadata["doc_id"] = content_hash
            
            # 批量添加文档
            ids = self.vector_store.add_documents(documents)
            logger.info(f"成功添加 {len(ids)} 个文档到向量数据库")
            return ids
        except Exception as e:
            logger.error(f"添加文档失败: {e}")
            raise
    
    def similarity_search(self, query: str, k: int = None) -> List[Document]:
        """相似性搜索"""
        if k is None:
            k = settings.top_k
        
        try:
            results = self.vector_store.similarity_search_with_score(
                query=query,
                k=k
            )
            
            # 过滤低相似度结果
            filtered_results = []
            for doc, score in results:
                if score >= settings.similarity_threshold:
                    doc.metadata["similarity_score"] = float(score)
                    filtered_results.append(doc)
            
            logger.info(f"搜索到 {len(filtered_results)} 个相关文档")
            return filtered_results
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []
    
    def delete_documents(self, file_path: str = None) -> bool:
        """删除文档"""
        try:
            if file_path:
                # 删除特定文件的文档
                collection = self.vector_store._collection
                collection.delete(where={"file_path": file_path})
                logger.info(f"已删除文件 {file_path} 的所有文档")
            else:
                # 清空所有文档
                self.vector_store.delete_collection()
                self.vector_store = Chroma(
                    persist_directory=settings.chroma_persist_directory,
                    embedding_function=self.embeddings,
                    collection_name="rag_documents"
                )
                logger.info("已清空所有文档")
            return True
        except Exception as e:
            logger.error(f"删除文档失败: {e}")
            return False


class RAGSystem:
    """RAG系统核心"""
    
    def __init__(self):
        self.doc_processor = DocumentProcessor()
        self.vector_store = VectorStoreManager()
        logger.info("RAG系统初始化完成")
    
    def ingest_document(self, file_path: str) -> Dict[str, Any]:
        """摄取文档"""
        try:
            if not os.path.exists(file_path):
                return {"success": False, "error": f"文件不存在: {file_path}"}
            
            # 处理文档
            chunks = self.doc_processor.process_file(file_path)
            
            # 添加到向量数据库
            ids = self.vector_store.add_documents(chunks)
            
            return {
                "success": True,
                "file_name": os.path.basename(file_path),
                "chunks_count": len(chunks),
                "document_ids": ids
            }
            
        except Exception as e:
            logger.error(f"文档摄取失败: {e}")
            return {"success": False, "error": str(e)}
    
    def query(self, question: str, k: int = None) -> Dict[str, Any]:
        """查询"""
        try:
            # 检索相关文档
            relevant_docs = self.vector_store.similarity_search(question, k)
            
            if not relevant_docs:
                return {
                    "success": True,
                    "question": question,
                    "relevant_documents": [],
                    "answer": "未找到相关信息",
                    "sources": []
                }
            
            # 构建上下文
            context = "\n\n".join([
                f"来源: {doc.metadata.get('file_name', '未知')}\n"
                f"相似度: {doc.metadata.get('similarity_score', 0):.3f}\n"
                f"内容: {doc.page_content}"
                for doc in relevant_docs
            ])
            
            # 生成答案（简化版，实际可集成LLM）
            answer = self._generate_answer(question, context)
            
            return {
                "success": True,
                "question": question,
                "relevant_documents": [
                    {
                        "content": doc.page_content[:200] + "...",
                        "file": doc.metadata.get("file_name"),
                        "score": doc.metadata.get("similarity_score", 0)
                    }
                    for doc in relevant_docs
                ],
                "answer": answer,
                "sources": [doc.metadata.get("file_name") for doc in relevant_docs]
            }
            
        except Exception as e:
            logger.error(f"查询失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _generate_answer(self, question: str, context: str) -> str:
        """生成答案（简化版）"""
        # 这里可以替换为真实的LLM调用
        # 为了简化，这里只返回相关内容的摘要
        return f"根据文档信息，相关内容如下：\n\n{context}\n\n请参考以上信息回答您的问题。"
    
    def clear_database(self, file_path: str = None) -> Dict[str, Any]:
        """清空数据库"""
        try:
            success = self.vector_store.delete_documents(file_path)
            return {
                "success": success,
                "message": f"已清除{'指定文件' if file_path else '所有'}文档"
            }
        except Exception as e:
            logger.error(f"清空数据库失败: {e}")
            return {"success": False, "error": str(e)}