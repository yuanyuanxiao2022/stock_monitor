#!/usr/bin/env python3
"""
手动运行week_low_suck策略的脚本
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from strategies.week_low_suck import WeekLowSuckStrategy
from log.logger import logger

def main():
    logger.info("Manually running WeekLowSuckStrategy...")
    
    try:
        # 创建策略实例
        strategy = WeekLowSuckStrategy()
        
        # 执行策略
        strategy.execute()
        
        logger.info("WeekLowSuckStrategy executed successfully.")
        print("WeekLowSuckStrategy executed successfully.")
        
    except Exception as e:
        logger.error(f"Error running WeekLowSuckStrategy: {e}")
        print(f"Error running WeekLowSuckStrategy: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()