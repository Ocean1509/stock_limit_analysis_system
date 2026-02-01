#!/bin/bash

# 项目初始化脚本

set -e  # 遇到错误时停止执行

echo "开始初始化股票涨停跌停分析系统..."

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
echo "检测到Python版本: $PYTHON_VERSION"

# 检查是否安装了必要的工具
if ! command -v pip &> /dev/null; then
    echo "错误: pip未安装"
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "警告: Docker未安装，部分功能可能无法使用"
fi

if ! command -v docker-compose &> /dev/null; then
    echo "警告: Docker Compose未安装，部分功能可能无法使用"
fi

# 创建虚拟环境
echo "创建虚拟环境..."
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 升级pip
pip install --upgrade pip

# 安装依赖
echo "安装依赖包..."
pip install -r requirements.txt

# 如果存在开发依赖，也安装
if [ -f requirements-dev.txt ]; then
    echo "安装开发依赖包..."
    pip install -r requirements-dev.txt
fi

# 创建必要的目录
echo "创建目录结构..."
mkdir -p logs/app logs/tasks logs/data
mkdir -p data/raw data/processed data/models

# 初始化数据库
echo "初始化数据库..."
if [ -f src/database/init_db.py ]; then
    python src/database/init_db.py
else
    echo "数据库初始化脚本不存在，跳过..."
fi

# 初始化配置
if [ ! -f .env ]; then
    echo "创建环境配置文件..."
    cp .env.example .env
    echo "请编辑 .env 文件以配置环境变量"
fi

# 初始化Git hooks (如果存在)
if [ -d .git ]; then
    echo "初始化Git hooks..."
    if [ -f scripts/pre-commit ]; then
        cp scripts/pre-commit .git/hooks/
        chmod +x .git/hooks/pre-commit
    fi
fi

echo "项目初始化完成！"
echo ""
echo "接下来的步骤："
echo "1. 编辑 .env 文件配置环境变量"
echo "2. 运行 'source venv/bin/activate' 激活虚拟环境"
echo "3. 运行 'python -m alembic upgrade head' 升级数据库"
echo "4. 运行 'uvicorn src.api.main:app --reload' 启动服务"