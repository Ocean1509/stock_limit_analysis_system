# 开发指南

## 1. 项目结构

```
stock_limit_analysis_system/
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── Makefile
├── config/                    # 配置文件
├── data/                      # 数据目录
├── src/                       # 源代码
│   ├── core/                  # 核心模块
│   ├── data_collection/       # 数据采集模块
│   ├── data_processing/       # 数据处理模块
│   ├── database/              # 数据库模块
│   ├── analysis_engine/       # 分析引擎模块
│   ├── strategy/              # 策略模块
│   ├── ml_models/             # 机器学习模块
│   ├── monitoring/            # 监控预警模块
│   ├── tasks/                 # 异步任务模块
│   ├── api/                   # API服务模块
│   ├── notification/          # 通知模块
│   ├── utils/                 # 工具函数模块
│   └── cli/                   # 命令行接口
├── web_frontend/              # 前端项目
├── nginx/                     # Nginx配置
├── docs/                      # 文档目录
├── tests/                     # 测试目录
├── scripts/                   # 实用脚本
├── logs/                      # 日志目录
└── docker/                    # Docker相关配置
```

## 2. 开发环境搭建

### 2.1 本地开发环境

1. 克隆项目：
```bash
git clone <repository-url>
cd stock_limit_analysis_system
```

2. 创建虚拟环境：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

3. 安装依赖：
```bash
pip install -r requirements.txt -r requirements-dev.txt
```

4. 配置环境变量：
```bash
cp .env.example .env
# 编辑 .env 文件填入相应配置
```

### 2.2 Docker开发环境

使用Docker Compose启动开发环境：
```bash
docker-compose up -d --build
```

## 3. 代码规范

### 3.1 Python代码规范

- 遵循PEP 8代码风格
- 使用black格式化代码
- 使用flake8检查代码质量
- 使用mypy进行类型检查

```bash
# 格式化代码
make format

# 检查代码质量
make lint
```

### 3.2 命名规范

- 变量和函数名：使用snake_case
- 类名：使用PascalCase
- 常量：使用UPPER_CASE
- 私有成员：使用前缀下划线_

### 3.3 注释规范

- 使用英文注释
- 函数和类必须有docstring
- 复杂逻辑需要添加注释说明

## 4. 核心模块开发

### 4.1 数据采集模块

数据采集模块负责从多个数据源获取股票数据：

```python
from src.data_collection.collector import DataCollector

class MyDataCollector(DataCollector):
    def __init__(self):
        super().__init__("My Collector", "Custom data collector")
        
    def fetch_daily_data(self, symbol: str, start_date, end_date):
        # 实现数据采集逻辑
        pass
```

### 4.2 数据处理模块

数据处理模块负责清洗、转换和计算指标：

```python
from src.data_processing.processor import BaseProcessor

class MyDataProcessor(BaseProcessor):
    def process(self, data):
        # 实现数据处理逻辑
        pass
```

### 4.3 分析引擎模块

分析引擎模块实现各种分析算法：

```python
from src.analysis_engine.analyzer import BaseAnalyzer

class MyAnalyzer(BaseAnalyzer):
    def analyze(self, data):
        # 实现分析逻辑
        return {"result": "analysis_result"}
```

## 5. API开发

### 5.1 添加新的API端点

在`src/api/routers`目录下创建新的路由文件：

```python
from fastapi import APIRouter, Depends
from src.api.dependencies import get_current_user

router = APIRouter()

@router.get("/my_endpoint")
async def my_endpoint(current_user = Depends(get_current_user)):
    return {"message": "Hello World"}
```

在`src/api/main.py`中注册路由：

```python
from src.api.routers import my_router

app.include_router(my_router.router, prefix="/api/v1/my", tags=["my"])
```

### 5.2 数据验证

使用Pydantic模型进行数据验证：

```python
from pydantic import BaseModel

class MyRequest(BaseModel):
    symbol: str
    date: str
```

## 6. 数据库操作

### 6.1 定义模型

在`src/database/models.py`中定义数据库模型：

```python
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class MyModel(Base):
    __tablename__ = "my_table"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, index=True)
    name = Column(String)
```

### 6.2 数据库迁移

创建数据库迁移：
```bash
make db-migrate
```

升级数据库：
```bash
make db-upgrade
```

## 7. 测试

### 7.1 单元测试

在`tests/unit/`目录下编写单元测试：

```python
import pytest
from src.my_module import MyClass

def test_my_function():
    # 测试代码
    assert True
```

运行测试：
```bash
make test
```

### 7.2 集成测试

在`tests/integration/`目录下编写集成测试。

## 8. 前端开发

前端使用Vue.js 3 + Element Plus + ECharts：

```bash
cd web_frontend
npm install
npm run serve  # 开发模式
npm run build  # 生产构建
```

## 9. 任务调度

使用Celery进行异步任务处理：

```python
from src.tasks.celery_app import celery

@celery.task
def my_background_task(param):
    # 后台任务逻辑
    pass
```

## 10. 日志记录

使用配置好的日志记录器：

```python
from src.config.logging_config import get_logger

logger = get_logger(__name__)
logger.info("This is an info message")
logger.error("This is an error message")
```

## 11. 配置管理

使用配置类管理应用设置：

```python
from src.config.settings import settings

database_url = settings.database_url
```

## 12. 异常处理

定义自定义异常并正确处理：

```python
from src.core.exceptions import MyCustomException

try:
    # 可能抛出异常的代码
    pass
except MyCustomException as e:
    logger.error(f"Custom exception occurred: {e.message}")
```

## 13. 提交代码

1. 确保代码通过所有测试
2. 运行代码格式化和检查
3. 提交代码到版本控制

```bash
make format
make lint
git add .
git commit -m "Description of changes"
git push origin main
```

## 14. CI/CD

项目使用GitHub Actions进行持续集成和部署。提交代码后会自动运行测试和代码检查。

## 15. 性能优化

- 使用缓存减少重复计算
- 优化数据库查询
- 使用异步处理提高并发能力
- 合理使用索引