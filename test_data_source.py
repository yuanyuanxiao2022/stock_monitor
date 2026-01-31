import sys
import os
import pandas as pd

# Add current directory to sys.path
sys.path.append(os.getcwd())

from utils.data_utils import get_stock_history
from config.dev_config import DevConfig
from config import config

# 临时修改配置以测试
# 1. 测试 Akshare (默认)
print("Testing Akshare source...")
config.DATA_SOURCE_PRIORITY = ["akshare", "tushare"]
df = get_stock_history("600519.SH", period='weekly', limit=5)
if df is not None:
    print("Akshare/Mock result head:")
    print(df.head())
else:
    print("Akshare failed.")

print("-" * 20)

# 2. 测试 Tushare (预期失败或跳过，因为没有Token)
print("Testing Tushare source (expect fallback or failure)...")
config.DATA_SOURCE_PRIORITY = ["tushare", "akshare"]
# 确保 Token 是无效的以触发失败逻辑
config.TUSHARE_TOKEN = "INVALID_TOKEN" 

df = get_stock_history("600519.SH", period='weekly', limit=5)
if df is not None:
    print("Tushare/Fallback result head:")
    print(df.head())
else:
    print("Tushare failed.")
