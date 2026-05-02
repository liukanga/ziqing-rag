#!/bin/bash

# RAG系统启动脚本
cd "$(dirname "$0")"

# 激活虚拟环境
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "错误: 未找到虚拟环境，请先运行 setup_env.sh"
    exit 1
fi

# 检查环境变量
if [ ! -f ".env" ]; then
    echo "警告: 未找到.env文件，使用默认配置"
    cp .env.example .env 2>/dev/null || echo "使用内置配置"
fi

# 创建必要目录
mkdir -p logs data/uploads chroma_db

# 启动服务
echo "正在启动RAG系统..."
python api_server.py