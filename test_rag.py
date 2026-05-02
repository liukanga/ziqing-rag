#!/usr/bin/env python3
# RAG系统测试脚本

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag_core import RAGSystem
import time

def test_system():
    """测试RAG系统"""
    print("=" * 50)
    print("RAG系统测试")
    print("=" * 50)
    
    # 初始化系统
    print("初始化RAG系统...")
    rag = RAGSystem()
    
    # 测试文档处理
    test_files = [
        "./docs/sample.txt",  # 你可以创建这个文件
        "./docs/test.md"      # 你可以创建这个文件
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            print(f"\n处理文档: {file_path}")
            start = time.time()
            result = rag.ingest_document(file_path)
            elapsed = time.time() - start
            
            if result["success"]:
                print(f"  ✓ 成功: 生成 {result['chunks_count']} 个chunk")
                print(f"  耗时: {elapsed:.2f}秒")
            else:
                print(f"  ✗ 失败: {result.get('error', '未知错误')}")
        else:
            print(f"\n文档不存在: {file_path}")
            print("  跳过...")
    
    # 测试查询
    test_queries = [
        "什么是人工智能？",
        "系统有哪些功能？",
        "如何上传文档？"
    ]
    
    print("\n" + "=" * 50)
    print("测试查询功能")
    print("=" * 50)
    
    for query in test_queries:
        print(f"\n查询: {query}")
        start = time.time()
        result = rag.query(query)
        elapsed = time.time() - start
        
        if result["success"]:
            print(f"  ✓ 找到 {len(result['relevant_documents'])} 个相关文档")
            print(f"  回答: {result['answer'][:100]}...")
            print(f"  耗时: {elapsed:.2f}秒")
        else:
            print(f"  ✗ 查询失败: {result.get('error', '未知错误')}")
    
    # 测试清空
    print("\n" + "=" * 50)
    print("测试清空功能")
    print("=" * 50)
    
    confirm = input("\n是否清空数据库？(y/n): ")
    if confirm.lower() == 'y':
        result = rag.clear_database()
        if result["success"]:
            print("  ✓ 数据库已清空")
        else:
            print(f"  ✗ 清空失败: {result.get('error', '未知错误')}")
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    test_system()