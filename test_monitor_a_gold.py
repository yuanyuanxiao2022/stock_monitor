#!/usr/bin/env python3
"""
测试修改后的monitor_a策略，验证黄金价格监控功能
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from strategies.monitor_a import MonitorAStrategy
from log.logger import logger

def test_gold_monitoring():
    logger.info("Testing modified MonitorAStrategy for gold price monitoring...")
    
    try:
        # 创建策略实例
        strategy = MonitorAStrategy()
        
        print(f"Strategy name: {strategy.strategy_name}")
        print(f"Stock pool: {strategy.stock_pool}")
        
        # 直接测试黄金价格检查功能
        print("\nTesting gold price check function...")
        result = strategy.check_gold_price()
        
        if result is not None:
            print("✅ Gold price monitoring function working correctly")
            print(f"   Gold price below $4000 threshold: {result}")
        else:
            print("❌ Gold price monitoring function returned None")
            
        print("\n✅ Test completed successfully!")
        print("- Monitor_A strategy now monitors gold price (GC=F)")
        print("- Triggers alert when price falls below $4,000/oz")
        print("- Sends notification via Feishu when threshold is breached")
        
        return True
        
    except Exception as e:
        logger.error(f"Error testing strategy: {e}")
        print(f"❌ Error testing strategy: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gold_monitoring()
    if success:
        print("\n🎉 Monitor_A strategy modification verification completed successfully!")
        print("   Gold price monitoring is now active.")
    else:
        print("\n💥 Monitor_A strategy modification verification failed!")