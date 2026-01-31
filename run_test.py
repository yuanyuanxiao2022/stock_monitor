import os
import sys
import logging
# from dotenv import load_dotenv # 移除依赖
from log.logger import logger

# 手动加载 .env
def load_env_manual():
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        print(f"Loading .env from {env_path}")
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    # 简单的去引号处理
                    value = value.strip()
                    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                        value = value[1:-1]
                    os.environ[key.strip()] = value
    else:
        print("No .env file found.")

load_env_manual()

# 延迟导入，以便在导入失败时给出提示
try:
    from utils.deepseek_utils import LLMClient
    from strategies.week_breakthrough_strategy import WeekBreakthroughStrategy
    from utils.data_utils import get_stock_history
except ImportError as e:
    print(f"CRITICAL ERROR: Missing dependencies. {e}")
    print("Please ensure you have installed: requests, pandas, schedule")
    sys.exit(1)

# 配置日志输出到控制台，方便查看
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

def test_llm():
    print("\n=== Testing LLM Client ===")
    client = LLMClient()
    print(f"Base URL: {client.base_url}")
    print(f"Model: {client.model}")
    
    if not client.api_key or "sk-" not in client.api_key:
        print("WARNING: API Key seems invalid or not set. Skipping actual call.")
        return

    try:
        response = client.analyze("Hello, are you working? Reply with 'Yes, I am working.'")
        print(f"LLM Response: {response}")
    except Exception as e:
        print(f"LLM Test Failed: {e}")

def test_data_fetching():
    print("\n=== Testing Data Fetching ===")
    stock_code = "600519.SH" # 茅台
    print(f"Fetching weekly data for {stock_code}...")
    try:
        df = get_stock_history(stock_code, period='weekly', limit=10)
        if df is not None and not df.empty:
            print("Data fetched successfully:")
            print(df.tail())
        else:
            print("Failed to fetch data (returned None or empty).")
    except Exception as e:
        print(f"Data Fetching Error: {e}")

def test_strategy():
    print("\n=== Testing Strategy: WeekBreakthroughStrategy ===")
    strategy = WeekBreakthroughStrategy()
    # 临时覆盖股票池，只测一只
    strategy.stock_pool = ["600519.SH"] 
    
    print(f"Running strategy on: {strategy.stock_pool}")
    try:
        strategy.run()
        print("Strategy execution completed.")
    except Exception as e:
        print(f"Strategy Execution Error: {e}")

if __name__ == "__main__":
    print("Starting System Test...")
    
    # 1. Test LLM
    test_llm()
    
    # 2. Test Data
    test_data_fetching()
    
    # 3. Test Strategy
    test_strategy()
    
    print("\nTest Completed.")
