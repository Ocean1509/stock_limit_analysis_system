# API接口文档

## 概述

股票涨停跌停分析系统提供RESTful API接口，用于访问各类股票分析数据。

## 基础信息

- **Base URL**: `http://localhost:8000/api/v1`
- **协议**: HTTPS (生产环境) / HTTP (开发环境)
- **数据格式**: JSON
- **认证方式**: JWT Token

## 通用响应格式

```json
{
  "success": true,
  "code": 200,
  "message": "请求成功",
  "data": {},
  "timestamp": "2023-10-01T12:00:00Z"
}
```

## 接口详情

### 股票数据接口

#### 获取股票列表
- **URL**: `/stocks/list`
- **Method**: GET
- **Description**: 获取所有股票列表
- **Parameters**:
  - `page` (optional, integer): 页码，默认为1
  - `size` (optional, integer): 每页数量，默认为50
  - `market` (optional, string): 市场类型(SH/SZ/BJ)
  - `sector` (optional, string): 板块类型

```json
{
  "success": true,
  "code": 200,
  "data": {
    "items": [
      {
        "symbol": "000001",
        "name": "平安银行",
        "market": "SZ",
        "industry": "金融",
        "price": 15.25,
        "change_percent": 2.34,
        "volume": 12345678
      }
    ],
    "total": 1000,
    "page": 1,
    "size": 50
  }
}
```

#### 获取股票日线数据
- **URL**: `/stocks/{symbol}/daily`
- **Method**: GET
- **Description**: 获取指定股票的日线数据
- **Parameters**:
  - `symbol` (required, string): 股票代码
  - `start_date` (optional, string): 开始日期(YYYY-MM-DD)
  - `end_date` (optional, string): 结束日期(YYYY-MM-DD)
  - `limit` (optional, integer): 返回记录数限制

### 涨跌停分析接口

#### 获取涨跌停数据
- **URL**: `/analysis/limit`
- **Method**: GET
- **Description**: 获取涨跌停统计数据
- **Parameters**:
  - `date` (optional, string): 日期(YYYY-MM-DD)，默认为今天
  - `limit_type` (optional, string): 涨跌停类型(up/down)
  - `sector` (optional, string): 板块筛选

#### 获取涨跌停排行榜
- **URL**: `/analysis/limit/rankings`
- **Method**: GET
- **Description**: 获取涨跌停排行榜
- **Parameters**:
  - `date` (required, string): 日期(YYYY-MM-DD)
  - `rank_type` (optional, string): 排行榜类型(count/volume/turnover)

### 板块分析接口

#### 获取板块数据
- **URL**: `/sectors/list`
- **Method**: GET
- **Description**: 获取所有板块数据
- **Parameters**:
  - `date` (optional, string): 日期，默认为今天
  - `sort_by` (optional, string): 排序字段(change_percent/volume)

#### 获取板块成分股
- **URL**: `/sectors/{sector_code}/stocks`
- **Method**: GET
- **Description**: 获取指定板块的成分股
- **Parameters**:
  - `sector_code` (required, string): 板块代码
  - `date` (optional, string): 日期

### 策略接口

#### 获取策略列表
- **URL**: `/strategies/list`
- **Method**: GET
- **Description**: 获取所有可用策略

#### 策略回测
- **URL**: `/strategies/backtest`
- **Method**: POST
- **Description**: 执行策略回测
- **Request Body**:
```json
{
  "strategy_id": "limit_strategy",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31",
  "initial_capital": 100000,
  "parameters": {}
}
```

### 预警接口

#### 创建预警规则
- **URL**: `/alerts/create`
- **Method**: POST
- **Description**: 创建新的预警规则
- **Request Body**:
```json
{
  "symbol": "000001",
  "alert_type": "limit_up",
  "threshold": 9.8,
  "enabled": true,
  "notification_methods": ["email", "wechat"]
}
```

#### 获取预警列表
- **URL**: `/alerts/list`
- **Method**: GET
- **Description**: 获取当前有效的预警列表

## 认证

大部分API需要认证，需在请求头中添加：
```
Authorization: Bearer {jwt_token}
```

## 错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
| 10001 | 数据源不可用 |
| 10002 | 数据不足 |
| 10003 | 模型未训练 |