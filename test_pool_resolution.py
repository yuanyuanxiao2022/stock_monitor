import sys
import os

# Add current directory to sys.path
sys.path.append(os.getcwd())

from strategies.week_low_suck import WeekLowSuckStrategy
from strategies.monitor_a import MonitorAStrategy
from strategies.monitor_b import MonitorBStrategy
from log.logger import logger

def test_strategies():
    print("Testing WeekLowSuckStrategy (Should be overridden by config to ['600519.SH'])...")
    s1 = WeekLowSuckStrategy()
    print(f"Pool: {s1.stock_pool}")

    print("\nTesting MonitorAStrategy (Should be default HSI components)...")
    s2 = MonitorAStrategy()
    print(f"Pool: {s2.stock_pool}")

    print("\nTesting MonitorBStrategy (Should be default 000905 components + 000002.SH)...")
    s3 = MonitorBStrategy()
    print(f"Pool: {s3.stock_pool}")

if __name__ == "__main__":
    test_strategies()
