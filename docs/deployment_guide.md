# 部署指南

## 1. 环境要求

### 1.1 硬件要求
- CPU: 4核以上
- 内存: 8GB以上
- 存储: 100GB以上可用空间
- 网络: 稳定的互联网连接

### 1.2 软件要求
- Docker: 20.10+
- Docker Compose: 1.28+
- Git: 2.25+
- Python: 3.11 (如果本地运行)

## 2. 部署步骤

### 2.1 克隆代码仓库
```bash
git clone https://github.com/your-repo/stock_limit_analysis_system.git
cd stock_limit_analysis_system
```

### 2.2 配置环境变量
创建 `.env` 文件并填入相应配置：
```bash
cp .env.example .env
vim .env
```

需要配置以下参数：
- `DATABASE_URL`: 数据库连接地址
- `REDIS_URL`: Redis连接地址
- `TUSHARE_TOKEN`: Tushare API Token (可选)
- `AKSHARE_TOKEN`: AKShare配置 (可选)
- `JWT_SECRET_KEY`: JWT密钥
- `CELERY_BROKER_URL`: Celery消息代理地址

### 2.3 构建和启动服务
```bash
# 构建并启动所有服务
docker-compose up -d

# 或者构建镜像
docker-compose build

# 启动服务
docker-compose up -d
```

### 2.4 初始化数据库
```bash
# 进入后端容器执行数据库迁移
docker exec -it stock_limit_analysis_system-backend-1 bash
python -m alembic upgrade head
exit
```

## 3. 服务管理

### 3.1 启动服务
```bash
# 启动所有服务
docker-compose up -d

# 启动特定服务
docker-compose up -d backend db redis
```

### 3.2 停止服务
```bash
# 停止所有服务
docker-compose down

# 停止特定服务
docker-compose stop backend
```

### 3.3 查看服务状态
```bash
# 查看所有服务状态
docker-compose ps

# 查看服务日志
docker-compose logs backend
docker-compose logs db
docker-compose logs redis
```

## 4. 配置说明

### 4.1 数据库配置
系统使用PostgreSQL作为主数据库，配置如下：
- 数据库名: stock_analysis
- 用户名: postgres
- 密码: 从环境变量读取
- 端口: 5432

### 4.2 缓存配置
使用Redis作为缓存和Celery消息代理：
- 地址: redis:6379
- 数据库: 0

### 4.3 异步任务配置
- Celery Worker: 处理数据采集、分析等耗时任务
- Celery Beat: 处理定时任务调度

## 5. 数据采集配置

### 5.1 配置数据源
在配置文件中启用相应的数据采集器：
- AKShare (默认启用)
- Tushare (需要Token)
- 东方财富 (Web抓取)

### 5.2 定时任务
系统内置以下定时任务：
- 每日9:30采集日线数据
- 每日16:00采集涨跌停数据
- 每日17:00采集板块数据
- 每日16:30采集资金流向数据

## 6. 监控和维护

### 6.1 日志管理
日志文件位置：
- 应用日志: `/logs/app/`
- 任务日志: `/logs/tasks/`
- 数据日志: `/logs/data/`

### 6.2 性能监控
- 使用Prometheus + Grafana进行性能监控 (可选)
- 定期检查数据库性能
- 监控Redis内存使用情况

### 6.3 数据备份
定期备份数据库：
```bash
# 备份数据库
docker exec stock_limit_analysis_system-db-1 pg_dump -U postgres stock_analysis > backup_$(date +%Y%m%d).sql
```

## 7. 故障排除

### 7.1 常见问题
1. **服务无法启动**: 检查端口占用和环境变量配置
2. **数据库连接失败**: 确认数据库服务状态和连接参数
3. **数据采集失败**: 检查网络连接和API Token有效性

### 7.2 日志排查
```bash
# 查看后端服务日志
docker-compose logs backend | tail -100

# 查看Celery Worker日志
docker-compose logs celery-worker
```

## 8. 生产环境部署建议

### 8.1 安全配置
- 使用HTTPS
- 配置防火墙规则
- 定期更新系统和依赖

### 8.2 性能优化
- 配置数据库连接池
- 启用Redis持久化
- 优化SQL查询

### 8.3 高可用性
- 数据库主从复制
- 多实例部署
- 负载均衡配置