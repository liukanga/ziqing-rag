#!/bin/bash

# 简易RAG系统环境安装脚本
echo "正在设置RAG系统环境..."

# 更新系统
sudo apt-get update
sudo apt-get upgrade -y

# 安装基础依赖
sudo apt-get install -y \
    python3.10 \
    python3.10-venv \
    python3-pip \
    git \
    wget \
    curl \
    build-essential \
    libpq-dev

# 创建项目目录
mkdir -p ~/ziqing-rag/{data,docs,models,logs}
cd ~/ziqing-rag

# 创建Python虚拟环境
python3.10 -m venv venv
source venv/bin/activate

# 安装Python依赖
cat > requirements.txt << 'EOF'
# 核心依赖
langchain==0.2.1
langchain-community==0.0.10
langchain-core==0.2.0
langchain-text-splitters==0.0.1
langchain-chroma==0.0.3
langchain-openai==0.0.5

# 向量数据库
chromadb==0.4.22
sentence-transformers==2.2.2

# 嵌入模型
torch==2.0.1
transformers==4.35.2

# 文档处理
pypdf==3.17.0
pymupdf==1.23.8
python-docx==1.1.0
markdown==3.5.2
beautifulsoup4==4.12.2

# Web框架
fastapi==0.104.1
uvicorn==0.24.0
python-multipart==0.0.6
pydantic==2.5.0
pydantic-settings==2.1.0

# 其他工具
numpy==1.24.3
pandas==2.1.3
tqdm==4.66.1
loguru==0.7.2
python-dotenv==1.0.0
EOF

pip install --upgrade pip
pip install -r requirements.txt

echo "环境设置完成！"