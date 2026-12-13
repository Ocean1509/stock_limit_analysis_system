# 测试更多股票的分析结果

## 需求背景
当前系统主要测试了深圳(000开头)和上海(600开头)的A股，对创业板(300开头)和科创板(688开头)支持有限。为了完善系统功能，需要增加对以下类型股票的分析测试：
1. 北京证券交易所股票(830, 43, 87等开头)
2. 科创板(688开头)
3. 创业板(300开头)
4. 注册制下主板股票(603开头)

## 技术方案
1. 扩展股票识别逻辑，支持更多交易所和板块
2. 修改测试数据和测试用例，覆盖新识别的股票类型
3. 更新分析服务的股票筛选逻辑
4. 确保资金流向数据采集器支持新股票类型

## 影响文件
1. src/data_collection/akshare_collector.py - 修改股票数据采集逻辑
2. src/services/fund_flow_analysis_service.py - 更新股票筛选标准
3. tests/test_akshare_store_to_db.py - 增加新股票类型的测试用例
4. tests/test_limit_up_stocks.py - 扩展测试覆盖范围

## 实现细节
主要修改点包括：

在AKShareCollector中增加对新交易所的支持：
```python
def is_valid_stock(self, symbol):
    # 现有检查
    if symbol.startswith(('00', '30', '60')):
        return True
    # 新增对北京证券交易所股票的支持
    if symbol.startswith(('43', '83', '87')):
        return True
    # 更严格的科创板检查
    if symbol.startswith('688'):
        return True
    return False
```

在分析服务中更新涨跌幅计算逻辑：
```python
def get_limit_threshold(self, symbol):
    if symbol.startswith(('30', '688')):  # 创业板和科创板
        return 0.20
    elif symbol.startswith(('43', '83', '87')):  # 北交所
        return 0.30
    elif symbol.startswith(('603', '605')):  # 注册制主板
        return 0.20
    else:  # 普通股票
        return 0.10
```

## 测试计划
1. 为每类股票添加至少3个测试用例
2. 确保分析服务能正确计算不同涨跌幅限制
3. 验证数据采集器能获取新股票数据
4. 检查资金流向分析对新股票类型的适配性

## 预期成果
- 系统支持分析北京证券交易所股票
- 完善对科创板和创业板的测试覆盖
- 正确识别并处理不同交易所的涨跌停规则
- 测试用例覆盖所有支持的股票类型