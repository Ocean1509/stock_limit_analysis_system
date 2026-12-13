# AGENTS.md

## 项目概览

- Python 3.11+；FastAPI + SQLAlchemy + PostgreSQL 后端，行情数据用 akshare / tushare，异步任务用 Celery + Redis。
- 后端代码在 `src/`，测试在 `tests/`，前端在 `web_frontend/`。

## 工程命令（优先使用 uv）

- 安装依赖：`uv pip install -e ".[dev]"`
- 代码检查并自动修复：`uv run ruff check --fix .`
- 格式化：`uv run ruff format .`
- 类型检查：`uv run pyright src`
- 测试：`uv run pytest -q`
- 单个测试：`uv run pytest tests/test_xxx.py -q`
- 启动 API：`uv run python run_api.py`
- Celery worker：`uv run celery -A src.tasks.celery_app worker --loglevel=info`

## 代码约定

- 新增 / 修改函数必须有类型注解；数据边界用 Pydantic 模型校验。
- 时间统一用带时区的 `datetime`（A 股为 `Asia/Shanghai`），不要用裸时间戳。
- 金额 / 价格注意精度，避免直接用浮点数做相等比较。
- 数据库访问通过 SQLAlchemy Session，不在路由层直接拼 SQL。
- 外部行情调用（akshare / tushare）必须加超时、重试与异常兜底；测试用 mock，不依赖真实网络。
- 新功能先写测试再实现（TDD）；提交前必须通过 ruff、pyright、pytest。

## 安全与边界

- 不要读取、打印或提交 `.env` 中的密钥（envsitter-guard 已启用）。
- 除非用户明确要求，不要执行会修改生产数据库的命令（如 `alembic downgrade`、`DROP`、`TRUNCATE`）。
- 不修改与当前任务无关的文件，改动保持聚焦。

## 工作流与工具

- superpowers 技能：需求澄清用 `brainstorming`，排障用 `systematic-debugging`，完成前用 `verification-before-completion`。
- Serena MCP：优先用符号级工具（`find_symbol`、`find_referencing_symbols`、`rename_symbol`）替代全文 grep。
- 提交前按顺序验证：`uv run ruff check .` → `uv run pyright src` → `uv run pytest -q`。
