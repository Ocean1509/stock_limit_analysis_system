stock_limit_analysis_system/
│
├── README.md                          # 项目说明文档
├── requirements.txt                   # Python依赖包
├── requirements-dev.txt               # 开发环境依赖
├── .env.example                       # 环境变量示例
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml                     # Python项目配置
├── Makefile                           # 便捷命令
│
├── config/                            # 配置文件目录
│   ├── __init__.py
│   ├── settings.py                    # 应用设置
│   ├── logging_config.py              # 日志配置
│   ├── constants.py                   # 常量定义
│   └── development.py                 # 开发环境配置
│
├── data/                              # 数据目录（非版本控制）
│   ├── raw/                           # 原始数据
│   │   ├── daily/                     # 每日原始数据
│   │   ├── tick/                      # 分时数据
│   │   └── backup/                    # 数据备份
│   │
│   ├── processed/                     # 处理后的数据
│   │   ├── indicators/                # 计算指标
│   │   ├── features/                  # 特征工程
│   │   └── reports/                   # 分析报告
│   │
│   └── models/                        # 模型数据
│       ├── trained/                   # 训练好的模型
│       └── predictions/               # 预测结果
│
├── src/                               # 源代码目录
│   │
│   ├── core/                          # 核心模块
│   │   ├── __init__.py
│   │   ├── exceptions.py              # 自定义异常
│   │   ├── base_class.py              # 基类定义
│   │   └── types.py                   # 类型定义
│   │
│   ├── data_collection/               # 数据采集模块
│   │   ├── __init__.py
│   │   ├── collector.py               # 数据采集基类
│   │   ├── akshare_collector.py       # AKShare采集器
│   │   ├── tushare_collector.py       # Tushare采集器（备用）
│   │   ├── eastmoney_collector.py     # 东方财富采集器
│   │   ├── scheduler.py               # 采集调度器
│   │   ├── validator.py               # 数据验证器
│   │   └── utils.py                   # 采集工具函数
│   │
│   ├── data_processing/               # 数据处理模块
│   │   ├── __init__.py
│   │   ├── cleaner.py                 # 数据清洗
│   │   ├── transformer.py             # 数据转换
│   │   ├── calculator.py              # 指标计算器
│   │   ├── feature_engineer.py        # 特征工程
│   │   ├── quality_checker.py         # 数据质量检查
│   │   └── pipeline.py                # 数据处理流水线
│   │
│   ├── database/                      # 数据库模块
│   │   ├── __init__.py
│   │   ├── models.py                  # SQLAlchemy模型定义
│   │   ├── crud.py                    # CRUD操作
│   │   ├── session.py                 # 数据库会话管理
│   │   ├── migrations/                # 数据库迁移脚本
│   │   │   ├── versions/
│   │   │   └── alembic.ini
│   │   └── init_db.py                 # 数据库初始化
│   │
│   ├── analysis_engine/               # 分析引擎模块
│   │   ├── __init__.py
│   │   ├── limit_analyzer.py          # 涨跌停分析器
│   │   ├── fund_flow_analyzer.py      # 资金流向分析器
│   │   ├── sector_analyzer.py         # 板块分析器
│   │   ├── pattern_recognizer.py      # 模式识别器
│   │   ├── scoring_system.py          # 多因子评分系统
│   │   ├── risk_controller.py         # 风险控制器
│   │   └── report_generator.py        # 报告生成器
│   │
│   ├── strategy/                      # 策略模块
│   │   ├── __init__.py
│   │   ├── base_strategy.py           # 策略基类
│   │   ├── limit_strategy.py          # 涨停板策略
│   │   ├── rotation_strategy.py       # 板块轮动策略
│   │   ├── portfolio_strategy.py      # 投资组合策略
│   │   ├── backtester.py              # 策略回测器
│   │   ├── optimizer.py               # 策略优化器
│   │   └── signals.py                 # 交易信号生成
│   │
│   ├── ml_models/                     # 机器学习模块
│   │   ├── __init__.py
│   │   ├── trainer.py                 # 模型训练器
│   │   ├── predictor.py               # 预测器
│   │   ├── lstm_model.py              # LSTM模型
│   │   ├── xgboost_model.py           # XGBoost模型
│   │   ├── ensemble_model.py          # 集成模型
│   │   └── feature_selector.py        # 特征选择器
│   │
│   ├── monitoring/                    # 监控预警模块
│   │   ├── __init__.py
│   │   ├── realtime_monitor.py        # 实时监控器
│   │   ├── alert_system.py            # 预警系统
│   │   ├── anomaly_detector.py        # 异常检测器
│   │   ├── performance_tracker.py     # 性能跟踪器
│   │   └── health_checker.py          # 健康检查
│   │
│   ├── tasks/                         # 异步任务模块
│   │   ├── __init__.py
│   │   ├── celery_app.py              # Celery应用配置
│   │   ├── daily_tasks.py             # 每日任务
│   │   ├── realtime_tasks.py          # 实时任务
│   │   ├── periodic_tasks.py          # 周期任务
│   │   └── task_utils.py              # 任务工具函数
│   │
│   ├── api/                           # API服务模块
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI应用入口
│   │   ├── dependencies.py            # 依赖注入
│   │   ├── middleware.py              # 中间件
│   │   │
│   │   ├── routers/                   # 路由模块
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py            # 分析结果路由
│   │   │   ├── stocks.py              # 股票数据路由
│   │   │   ├── sectors.py             # 板块数据路由
│   │   │   ├── strategies.py          # 策略路由
│   │   │   ├── alerts.py              # 预警路由
│   │   │   ├── reports.py             # 报告路由
│   │   │   └── dashboard.py           # 仪表板路由
│   │   │
│   │   ├── schemas/                   # Pydantic模型
│   │   │   ├── __init__.py
│   │   │   ├── stock.py               # 股票相关模型
│   │   │   ├── analysis.py            # 分析相关模型
│   │   │   ├── strategy.py            # 策略相关模型
│   │   │   └── response.py            # 响应模型
│   │   │
│   │   └── utils/                     # API工具函数
│   │       ├── auth.py                # 认证授权
│   │       ├── cache.py               # 缓存工具
│   │       └── rate_limiter.py        # 限流器
│   │
│   ├── notification/                  # 通知模块
│   │   ├── __init__.py
│   │   ├── base_notifier.py           # 通知基类
│   │   ├── email_notifier.py          # 邮件通知
│   │   ├── wechat_notifier.py         # 微信通知
│   │   ├── sms_notifier.py            # 短信通知
│   │   ├── telegram_notifier.py       # Telegram通知
│   │   └── template_manager.py        # 模板管理
│   │
│   ├── utils/                         # 工具函数模块
│   │   ├── __init__.py
│   │   ├── date_utils.py              # 日期时间工具
│   │   ├── file_utils.py              # 文件操作工具
│   │   ├── math_utils.py              # 数学工具
│   │   ├── finance_utils.py           # 金融计算工具
│   │   ├── cache_utils.py             # 缓存工具
│   │   └── decorators.py              # 装饰器
│   │
│   └── cli/                           # 命令行接口
│       ├── __init__.py
│       ├── main.py                    # CLI主程序
│       ├── commands.py                # 命令定义
│       └── utils.py                   # CLI工具函数
│
├── web_frontend/                      # 前端项目（Vue.js）
│   ├── public/
│   │   ├── index.html
│   │   └── favicon.ico
│   │
│   ├── src/
│   │   ├── main.js                    # 应用入口
│   │   ├── App.vue                    # 根组件
│   │   │
│   │   ├── assets/                    # 静态资源
│   │   │   ├── styles/
│   │   │   │   ├── main.scss
│   │   │   │   └── variables.scss
│   │   │   └── images/
│   │   │
│   │   ├── components/                # 通用组件
│   │   │   ├── common/
│   │   │   │   ├── BaseChart.vue
│   │   │   │   ├── BaseTable.vue
│   │   │   │   ├── BaseCard.vue
│   │   │   │   └── BaseFilter.vue
│   │   │   │
│   │   │   ├── layout/
│   │   │   │   ├── Header.vue
│   │   │   │   ├── Sidebar.vue
│   │   │   │   ├── Footer.vue
│   │   │   │   └── Layout.vue
│   │   │   │
│   │   │   └── charts/                # 图表组件
│   │   │       ├── SectorHeatmap.vue
│   │   │       ├── FundFlowChart.vue
│   │   │       ├── KLineChart.vue
│   │   │       └── RadarChart.vue
│   │   │
│   │   ├── views/                     # 页面视图
│   │   │   ├── Dashboard.vue          # 仪表板
│   │   │   ├── LimitAnalysis.vue      # 涨跌停分析
│   │   │   ├── SectorAnalysis.vue     # 板块分析
│   │   │   ├── StrategyBacktest.vue   # 策略回测
│   │   │   ├── RealTimeMonitor.vue    # 实时监控
│   │   │   ├── Reports.vue            # 报告中心
│   │   │   └── Settings.vue           # 系统设置
│   │   │
│   │   ├── router/                    # 路由配置
│   │   │   ├── index.js
│   │   │   └── routes.js
│   │   │
│   │   ├── store/                     # Vuex状态管理
│   │   │   ├── index.js
│   │   │   ├── modules/
│   │   │   │   ├── user.js
│   │   │   │   ├── stock.js
│   │   │   │   ├── analysis.js
│   │   │   │   └── alert.js
│   │   │   │
│   │   │   └── mutations.js
│   │   │
│   │   ├── api/                       # 前端API调用
│   │   │   ├── index.js
│   │   │   ├── stock.api.js
│   │   │   ├── analysis.api.js
│   │   │   ├── strategy.api.js
│   │   │   └── interceptors.js
│   │   │
│   │   ├── utils/                     # 前端工具函数
│   │   │   ├── request.js
│   │   │   ├── date.js
│   │   │   ├── format.js
│   │   │   └── validator.js
│   │   │
│   │   └── plugins/                   # 插件
│   │       ├── echarts.js
│   │       └── element-plus.js
│   │
│   ├── package.json
│   ├── vue.config.js
│   ├── babel.config.js
│   └── README.md
│
├── nginx/                             # Nginx配置
│   ├── nginx.conf
│   ├── ssl/                           # SSL证书
│   └── sites-available/
│       └── stock_analysis.conf
│
├── docs/                              # 文档目录
│   ├── architecture.md                # 架构设计文档
│   ├── api_docs.md                    # API接口文档
│   ├── database_design.md             # 数据库设计文档
│   ├── deployment_guide.md            # 部署指南
│   ├── user_manual.md                 # 用户手册
│   └── development_guide.md           # 开发指南
│
├── tests/                             # 测试目录
│   ├── __init__.py
│   ├── conftest.py                    # Pytest配置
│   │
│   ├── unit/                          # 单元测试
│   │   ├── test_data_collection.py
│   │   ├── test_data_processing.py
│   │   ├── test_analysis_engine.py
│   │   ├── test_strategy.py
│   │   └── test_utils.py
│   │
│   ├── integration/                   # 集成测试
│   │   ├── test_api.py
│   │   ├── test_database.py
│   │   └── test_tasks.py
│   │
│   ├── e2e/                           # 端到端测试
│   │   └── test_workflow.py
│   │
│   └── fixtures/                      # 测试数据
│       ├── test_data.json
│       └── mock_responses.py
│
├── scripts/                           # 实用脚本
│   ├── init_project.sh                # 项目初始化脚本
│   ├── backup_database.sh             # 数据库备份脚本
│   ├── deploy_production.sh           # 生产环境部署脚本
│   ├── data_pipeline.sh               # 数据流水线脚本
│   ├── monitor_system.sh              # 系统监控脚本
│   └── cleanup.sh                     # 清理脚本
│
├── logs/                              # 日志目录（运行时生成）
│   ├── app/
│   │   ├── app.log
│   │   ├── error.log
│   │   └── access.log
│   ├── tasks/
│   │   ├── celery.log
│   │   └── scheduled.log
│   └── data/
│       ├── collection.log
│       └── processing.log
│
└── docker/                            # Docker相关配置
    ├── backend/
    │   ├── Dockerfile
    │   └── entrypoint.sh
    ├── frontend/
    │   ├── Dockerfile
    │   └── nginx.conf
    ├── celery/
    │   ├── Dockerfile
    │   └── celery-entrypoint.sh
    └── postgres/
        ├── Dockerfile
        └── init.sql