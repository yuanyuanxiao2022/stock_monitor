import sys
import os
import pandas as pd
import time
from datetime import datetime

# Add current directory to sys.path
sys.path.append(os.getcwd())

from utils.data_utils import get_stock_history
from utils.db_utils import init_db
import utils.data_utils as data_utils

# 确保 DB 初始化
init_db()

stock_code = "600519.SH"

print(f"[{datetime.now()}] Test 1: First fetch (should hit API and cache)")
start_time = time.time()
df1 = get_stock_history(stock_code, period='daily', limit=5)
print(f"[{datetime.now()}] Test 1 finished in {time.time() - start_time:.2f}s")
if df1 is not None:
    print(f"Rows: {len(df1)}")
    print(df1.tail(2))

print("-" * 30)

print(f"[{datetime.now()}] Test 2: Second fetch (should hit DB, fast)")
start_time = time.time()
df2 = get_stock_history(stock_code, period='daily', limit=5)
print(f"[{datetime.now()}] Test 2 finished in {time.time() - start_time:.2f}s")
if df2 is not None:
    print(f"Rows: {len(df2)}")
    print(df2.tail(2))

print("-" * 30)

# 模拟强制更新（通过修改 DB 数据或删除 DB 数据，或者简单地等待一分钟看限流）
# 这里我们简单测试一下限流函数的逻辑
print(f"[{datetime.now()}] Test 3: Rate limit check logic")
# 临时修改间隔为 3 秒
original_interval = data_utils.API_INTERVAL
data_utils.API_INTERVAL = 3

data_utils.LAST_API_CALL_TIME = time.time() # 假装刚刚调用过
print("Simulating API call immediately (interval=3s)...")
start_time = time.time()
data_utils.wait_for_rate_limit()
print(f"[{datetime.now()}] Waited for {time.time() - start_time:.2f}s (expect ~3s)")

# 恢复
data_utils.API_INTERVAL = original_interval

# 恢复环境，避免影响后续测试太久，可以将 API_INTERVAL 临时改小
data_utils.API_INTERVAL = 2 # 改为2秒方便测试
print(f"[{datetime.now()}] Test 4: Short interval test (2s)")
data_utils.LAST_API_CALL_TIME = time.time()
time.sleep(1)
print("Calling wait_for_rate_limit after 1s...")
start_time = time.time()
data_utils.wait_for_rate_limit()
print(f"[{datetime.now()}] Waited for {time.time() - start_time:.2f}s (expect ~1s)")
