#!/bin/bash

# 批量处理文档脚本
cd "$(dirname "$0")"

# 激活虚拟环境
source venv/bin/activate

# 处理docs目录下的所有文档
DOCS_DIR="./docs"

if [ ! -d "$DOCS_DIR" ]; then
    echo "创建docs目录: $DOCS_DIR"
    mkdir -p "$DOCS_DIR"
    echo "请将要处理的文档放入 $DOCS_DIR 目录，然后重新运行此脚本"
    exit 0
fi

# 处理每种类型的文档
echo "开始处理文档..."
python -c "
import os
from rag_core import RAGSystem
from loguru import logger
import time

rag = RAGSystem()
docs_dir = './docs'

supported_ext = {'.pdf', '.txt', '.md', '.docx'}

for file_name in os.listdir(docs_dir):
    file_path = os.path.join(docs_dir, file_name)
    if os.path.isfile(file_path):
        ext = os.path.splitext(file_name)[1].lower()
        if ext in supported_ext:
            print(f'处理文件: {file_name}')
            start_time = time.time()
            result = rag.ingest_document(file_path)
            if result['success']:
                elapsed = time.time() - start_time
                print(f'  ✓ 成功处理，生成 {result[\"chunks_count\"]} 个chunk，耗时: {elapsed:.2f}秒')
            else:
                print(f'  ✗ 处理失败: {result.get(\"error\", \"未知错误\")}')
        else:
            print(f'跳过不支持的文件: {file_name}')
"