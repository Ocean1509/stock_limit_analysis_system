#!/usr/bin/env python3
"""
独立启动脚本
解决FastAPI导入路径问题
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import uvicorn
from api.main import app

if __name__ == "__main__":
    print("=" * 50)
    print("股票涨跌停资金流向分析系统 - API服务")
    print("=" * 50)
    print(f"API文档地址: http://localhost:8000/api/docs")
    print(f"健康检查: http://localhost:8000/health")
    print("按 Ctrl+C 停止服务")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)