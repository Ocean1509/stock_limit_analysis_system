# MySQL数据库配置指南

## 1. MySQL服务准备

### 启动MySQL服务
```bash
# macOS (使用Homebrew)
brew services start mysql

# 或者手动启动
sudo /usr/local/mysql/support-files/mysql.server start

# Linux (Ubuntu)
sudo systemctl start mysql
sudo systemctl enable mysql

# Windows
net start mysql
```

## 2. 创建数据库和用户

登录MySQL并执行以下SQL命令：

```sql
-- 创建数据库
CREATE DATABASE stock_limit_analysis 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 创建专用用户（推荐）
CREATE USER 'stock_user'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON stock_limit_analysis.* TO 'stock_user'@'localhost';
FLUSH PRIVILEGES;

-- 或者使用root用户（不推荐生产环境）
-- 确保root用户有相应权限
```

## 3. 环境变量配置

在项目根目录创建 `.env` 文件：

```bash
# MySQL连接配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=stock_user
DB_PASSWORD=your_secure_password
DB_NAME=stock_limit_analysis
DB_CHARSET=utf8mb4

# 连接池配置
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=3600
DB_POOL_PRE_PING=true

# 环境设置
ENVIRONMENT=development
```

## 4. 代码中使用环境变量

### 加载环境变量
```python
import os
from dotenv import load_dotenv

# 加载.env文件
load_dotenv()

# 配置将自动从环境变量读取
```

### 或者直接设置环境变量
```bash
export DB_HOST=localhost
export DB_USER=stock_user
export DB_PASSWORD=your_secure_password
export DB_NAME=stock_limit_analysis
```

## 5. 初始化数据库

运行初始化脚本：

```bash
cd /path/to/stock_limit_analysis_system
python src/database/init_mysql_db.py
```

## 6. 验证连接

运行测试脚本验证连接：

```bash
python tests/test_mysql_connection.py
```

## 7. 常见问题排查

### 连接被拒绝 (Access denied)
- 检查用户名和密码是否正确
- 确认用户是否有相应数据库权限
- 检查MySQL服务是否正在运行

### 数据库不存在
- 确认数据库名称拼写正确
- 确认数据库已创建

### 字符集问题
- 确认数据库使用 `utf8mb4` 字符集
- 这对于支持完整的UTF-8字符（包括emoji）很重要

## 8. 安全建议

- 不要在代码中硬编码数据库凭证
- 使用环境变量或配置文件管理敏感信息
- 在生产环境中使用专用数据库用户而非root用户
- 定期更换数据库密码
- 限制数据库用户的权限范围

## 9. 生产环境注意事项

```bash
# 生产环境环境变量示例
ENVIRONMENT=production
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40
DB_POOL_TIMEOUT=60
```

生产环境应使用更强的连接池配置和安全措施。