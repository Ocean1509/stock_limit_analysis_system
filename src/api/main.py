"""
FastAPI主应用入口
资金流向分析系统API
"""

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, date
from typing import List, Optional
import logging

from src.api.routers import fund_flow
from src.database.db_connection import get_db

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建FastAPI应用
app = FastAPI(
    title="股票涨停跌停资金流向分析系统",
    description="基于涨跌停股票的资金流向分析，为次日投资决策提供数据支持",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(fund_flow.router, prefix="/api/v1", tags=["资金流向分析"])


@app.get("/")
async def root():
    """API根路径"""
    return {
        "name": "股票涨停跌停资金流向分析系统",
        "version": "1.0.0",
        "status": "running",
        "docs": "/api/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)