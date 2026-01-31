import sys
import os

# Add current directory to sys.path
sys.path.append(os.getcwd())

from strategies.week_breakthrough_strategy import WeekBreakthroughStrategy
from log.logger import logger

def test_strategy():
    print("Testing WeekBreakthroughStrategy...")
    strategy = WeekBreakthroughStrategy()
    # 覆盖默认配置，使用一个测试股票
    strategy.stock_pool = ["TEST_STOCK.SH"] 
    
    print(f"Pool: {strategy.stock_pool}")
    strategy.execute()
    print("Strategy execution finished.")

if __name__ == "__main__":
    test_strategy()
