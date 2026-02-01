#!/usr/bin/env python3
"""
测试连板数字段的更新
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collection.akshare_collector import AkShareCollector


def test_board_num_field():
    """测试连板数字段"""
    print("=" * 60)
    print("测试连板数字段更新")
    print("=" * 60)
    
    collector = AkShareCollector()
    
    # 初始化采集器
    print("正在初始化AKShare采集器...")
    if collector.initialize():
        print("✓ AKShare采集器初始化成功")
    else:
        print("✗ AKShare采集器初始化失败")
        return False
    
    try:
        today = datetime.now()
        
        # 获取涨跌停数据
        limit_data = collector.fetch_limit_data(
            symbol="",  # 获取所有股票的涨跌停数据
            start_date=today,
            end_date=today
        )
        
        print(f"✓ 成功获取到 {len(limit_data)} 条涨跌停数据")
        
        # 打印包含连板数的信息
        print("\n连板数信息示例:")
        up_count_with_board_num_gt_1 = 0
        for i, data in enumerate(limit_data[:10]):  # 只看前10条
            board_num = data.get('zt_board_num', 1) if data.get('limit_type') == 'up' else data.get('dt_board_num', 1)
            if data.get('limit_type') == 'up' and board_num > 1:
                up_count_with_board_num_gt_1 += 1
            print(f"  {i+1}. 股票代码: {data.get('symbol')}, "
                  f"股票名称: {data.get('name')}, "
                  f"涨跌幅: {data.get('change_percent')}%, "
                  f"涨跌类型: {data.get('limit_type')}, "
                  f"连板数: {board_num}")
        
        print(f"\n涨停且连板数大于1的股票数量: {up_count_with_board_num_gt_1}")
        
        # 验证数据已存储到数据库
        print("\n正在验证数据库中的连板数字段...")
        
        # 从数据库中查询一些数据验证
        import mysql.connector
        from src.config.config_manager import get_config
        
        config = get_config()
        conn = mysql.connector.connect(
            host=config.db_host,
            port=config.db_port,
            user=config.db_username,
            password=config.db_password,
            database=config.db_name
        )
        
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT stock_code, stock_name, zt_board_num FROM stock_limit_up_data ORDER BY zt_board_num DESC LIMIT 5")
        
        results = cursor.fetchall()
        print("数据库中涨停板连板数最高的5只股票:")
        for row in results:
            print(f"  - {row['stock_code']} {row['stock_name']}: {row['zt_board_num']}连板")
        
        cursor.close()
        conn.close()
        
        print("✓ 连板数字段测试完成")
        return True
        
    except Exception as e:
        print(f"✗ 连板数字段测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("股票涨停跌停分析系统 - 连板数字段测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    success = test_board_num_field()
    
    print(f"\n" + "=" * 60)
    print("连板数字段测试结果")
    print("=" * 60)
    
    if success:
        print("✓ 连板数字段测试通过!")
        print("连板数字段已成功添加到数据库模型和数据采集流程中。")
    else:
        print("✗ 连板数字段测试失败!")
    
    print("=" * 60)


if __name__ == "__main__":
    main()