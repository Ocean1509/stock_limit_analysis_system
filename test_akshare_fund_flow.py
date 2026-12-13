#!/usr/bin/env python3
"""
测试AKShare资金流向数据采集
"""
import sys
sys.path.insert(0, 'src')

import akshare as ak
from datetime import datetime, timedelta

def test_akshare_fund_flow():
    """测试AKShare资金流向数据采集"""
    print("="*60)
    print("测试AKShare资金流向接口")
    print("="*60)
    
    test_stocks = [
        ('600036', 'sh', '招商银行'),
        ('000001', 'sz', '平安银行'),
        ('600519', 'sh', '贵州茅台'),
    ]
    
    for stock_code, market, name in test_stocks:
        print(f"\n测试 {name} ({stock_code})...")
        try:
            # 获取资金流向数据
            df = ak.stock_individual_fund_flow_em(symbol=stock_code, market=market)
            
            print(f"  ✓ 接口调用成功")
            print(f"  数据形状: {df.shape}")
            print(f"  列名: {list(df.columns)}")
            
            if not df.empty:
                latest = df.iloc[0]
                print(f"\n  最新数据 ({latest.get('日期', 'N/A')}):")
                print(f"    主力净流入: {latest.get('主力净流入', 'N/A')} 万")
                print(f"    大单净流入: {latest.get('大单净流入', 'N/A')} 万")
                print(f"    小单净流入: {latest.get('小单净流入', 'N/A')} 万")
                print(f"    净流入总计: {latest.get('净流入', 'N/A')} 万")
            else:
                print("  ⚠ 返回空数据")
                
        except Exception as e:
            print(f"  ✗ 调用失败: {e}")
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)

if __name__ == "__main__":
    test_akshare_fund_flow()