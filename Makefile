# 便捷命令
.PHONY: install dev run test clean db-migrate db-upgrade db-downgrade

# 安装依赖
install:
	pip install -r requirements.txt

# 安装开发依赖
install-dev:
	pip install -r requirements.txt -r requirements-dev.txt

# 启动开发服务器
dev:
	uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# 运行测试
test:
	pytest tests/

# 运行测试并生成覆盖率报告
test-cov:
	pytest tests/ --cov=src --cov-report=html

# 格式化代码
format:
	black src/

# 检查代码风格
lint:
	flake8 src/
	mypy src/

# 数据库迁移
db-migrate:
	python -m alembic revision --autogenerate

# 升级数据库
db-upgrade:
	python -m alembic upgrade head

# 降级数据库
db-downgrade:
	python -m alembic downgrade -1

# 启动Celery worker
celery-worker:
	celery -A src.tasks.celery_app worker --loglevel=info

# 启动Celery beat
celery-beat:
	celery -A src.tasks.celery_app beat --loglevel=info

# 清理临时文件
clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete