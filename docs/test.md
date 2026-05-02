# 简易RAG系统用户指南

## 系统要求
- Ubuntu 24.04
- 4核CPU
- 4GB内存
- 40GB硬盘空间

## 安装步骤
1. 运行 setup_env.sh 设置环境
2. 配置 .env 文件
3. 运行 run.sh 启动服务
4. 上传文档并开始查询

## API接口说明

### 上传文档
POST /upload
Content-Type: multipart/form-data
文件字段：file

### 查询文档
POST /query
Content-Type: application/json
参数：question (字符串)

### 清空数据库
POST /clear
可选参数：file_path (字符串)

## 性能优化
1. 使用轻量级嵌入模型
2. 合理的chunk大小设置
3. CPU模式运行，节省内存
4. 支持批量文档处理