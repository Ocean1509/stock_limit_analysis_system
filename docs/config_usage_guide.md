# 配置系统使用指南

## 1. 配置系统架构

```
环境变量/.env 文件
    ↓ (加载)
ConfigManager (配置管理器)
    ↓ (数据库配置)
DatabaseConfig (数据库配置)
    ↓ (数据库连接)
应用程序
```

## 2. 配置文件说明

### 2.1 `.env.example` - 配置模板
- **作用**: 提供环境变量配置的示例
- **使用**: 复制为 `.env` 并填入真实值

### 2.2 `src/config/config_manager.py` - 配置管理器
- **作用**: 加载和管理所有应用配置
- **功能**:
  - 从 `.env` 或环境变量加载配置
  - 验证配置有效性
  - 提供不同环境支持
  - 管理第三方API密钥

### 2.3 `src/config/database_config.py` - 数据库配置
- **作用**: 专门处理数据库配置
- **功能**:
  - 生成数据库连接URL
  - 管理连接池参数
  - 处理数据库凭证

## 3. 如何使用配置系统

### 3.1 设置环境变量
```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件，填入真实配置
vim .env
```

### 3.2 在代码中使用配置
```python
from src.config.config_manager import get_config
from src.config.database_config import DatabaseConfig

# 获取配置管理器
config = get_config()

# 获取数据库配置
db_config = DatabaseConfig()

# 使用配置信息
db_host = config.db_host
db_url = db_config.get_mysql_url()
```

### 3.3 数据库操作使用配置
```python
from src.database.db_connection import DatabaseManager

# 自动使用配置文件中的配置
db_manager = DatabaseManager()
```

## 4. 配置项说明

### 4.1 数据库配置
| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `DB_HOST` | 数据库主机 | localhost |
| `DB_PORT` | 数据库端口 | 3306 |
| `DB_USERNAME` | 数据库用户名 | root |
| `DB_PASSWORD` | 数据库密码 | password |
| `DB_NAME` | 数据库名 | stock_limit_analysis |
| `DB_CHARSET` | 字符集 | utf8mb4 |

### 4.2 连接池配置
| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `DB_POOL_SIZE` | 连接池大小 | 10 |
| `DB_MAX_OVERFLOW` | 最大溢出连接数 | 20 |
| `DB_POOL_TIMEOUT` | 连接超时 | 30 |

## 5. 环境支持

### 5.1 开发环境
```bash
ENVIRONMENT=development
```

### 5.2 生产环境
```bash
ENVIRONMENT=production
```

### 5.3 测试环境
```bash
ENVIRONMENT=testing
```

## 6. 安全最佳实践

1. **敏感信息管理**:
   - 将 `.env` 添加到 `.gitignore`
   - 不要在代码中硬编码敏感信息

2. **配置验证**:
   - 使用 `config.validate_config()` 验证配置
   - 在应用启动时验证配置有效性

3. **日志安全**:
   - 配置系统自动隐藏密码等敏感信息
   - 避免在日志中输出完整连接URL

## 7. 故障排除

### 7.1 配置未生效
- 检查 `.env` 文件路径是否正确
- 确认环境变量名称是否正确
- 检查配置管理器是否正确加载

### 7.2 数据库连接失败
- 验证数据库主机、端口、用户名、密码是否正确
- 检查数据库服务是否运行
- 确认数据库用户权限

### 7.3 配置验证失败
- 检查端口号范围（1-65535）
- 验证连接池参数是否合理
- 确认必需配置项是否提供

## 8. 代码示例

### 8.1 配置验证
```python
from src.config.config_manager import get_config

config = get_config()
if not config.validate_config():
    print("配置验证失败")
else:
    print("配置验证通过")
```

### 8.2 数据库连接
```python
from src.database.db_connection import DatabaseManager

try:
    db_manager = DatabaseManager()
    if db_manager.test_connection():
        print("数据库连接成功")
    else:
        print("数据库连接失败")
except Exception as e:
    print(f"数据库连接异常: {e}")
```