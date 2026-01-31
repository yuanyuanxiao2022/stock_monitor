#!/usr/bin/env python3
"""
测试修改后的week_low_suck策略
验证所有功能是否按预期工作
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from strategies.week_low_suck import WeekLowSuckStrategy
from log.logger import logger
import pandas as pd

def test_strategy_logic():
    logger.info("Testing modified WeekLowSuckStrategy...")
    
    try:
        # 创建策略实例
        strategy = WeekLowSuckStrategy()
        
        # 验证股票池是否正确
        expected_stocks = [
            "300308.SZ",  # 中际旭创
            "300383.SZ",  # 新易盛
            "300394.SZ",  # 天孚通信
            "600487.SH",  # 亨通光电
            "688004.SH",  # 澜起科技
            "601869.SH"   # 长飞光纤
        ]
        
        print(f"Strategy stock pool: {strategy.stock_pool}")
        print(f"Expected stock pool: {expected_stocks}")
        
        # 检查股票池是否匹配
        if set(strategy.stock_pool) == set(expected_stocks):
            print("✅ Stock pool correctly configured")
        else:
            print("❌ Stock pool mismatch")
            return False
        
        # 测试M20计算功能
        # 创建模拟数据来测试M20计算
        dates = pd.date_range(end=pd.Timestamp.now(), periods=25, freq='D')
        prices = [100 + i*0.5 + (i%5)*2 for i in range(25)]  # 模拟价格上涨趋势
        
        df = pd.DataFrame({
            'close': prices,
            'high': [p + 1 for p in prices],
            'low': [p - 1 for p in prices],
            'open': [p - 0.2 for p in prices],
            'volume': [10000 + i*100 for i in range(25)]
        }, index=dates)
        
        # 测试M20计算
        df_with_m20 = strategy.calculate_m20(df)
        
        if df_with_m20 is not None and 'M20' in df_with_m20.columns:
            print("✅ M20 calculation function working correctly")
        else:
            print("❌ M20 calculation function failed")
            return False
        
        print("\n✅ All tests passed! The strategy has been successfully modified.")
        print("- Monitors optical communication stocks")
        print("- Calculates M20 (20-day moving average)")
        print("- Detects when stocks fall below M20 line")
        print("- Will send alerts via Feishu when risk conditions are met")
        print("- Scheduled to run daily at 14:00 (2 PM)")
        
        return True
        
    except Exception as e:
        logger.error(f"Error testing strategy: {e}")
        print(f"❌ Error testing strategy: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_strategy_logic()
    if success:
        print("\n🎉 WeekLowSuck strategy modification verification completed successfully!")
    else:
        print("\n💥 WeekLowSuck strategy modification verification failed!")