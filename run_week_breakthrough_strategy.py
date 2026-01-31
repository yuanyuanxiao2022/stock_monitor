#!/usr/bin/env python3
"""
手动运行week_breakthrough_strategy策略的脚本
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from strategies.week_breakthrough_strategy import WeekBreakthroughStrategy
from log.logger import logger

def main():
    logger.info("Manually running WeekBreakthroughStrategy...")
    
    try:
        # 创建策略实例
        strategy = WeekBreakthroughStrategy()
        
        # 执行策略
        strategy.execute()
        
        logger.info("WeekBreakthroughStrategy executed successfully.")
        print("WeekBreakthroughStrategy executed successfully.")
        
    except Exception as e:
        logger.error(f"Error running WeekBreakthroughStrategy: {e}")
        print(f"Error running WeekBreakthroughStrategy: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()