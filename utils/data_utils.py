from config import config
from log.logger import logger
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
from utils.db_utils import save_daily_data, get_daily_data_from_db

# 尝试导入 tushare
try:
    import tushare as ts
except ImportError:
    ts = None

# 全局变量用于限流
LAST_API_CALL_TIME = 0
API_INTERVAL = 60  # 限制每分钟1次调用

def wait_for_rate_limit():
    """
    执行限流等待
    """
    global LAST_API_CALL_TIME
    now = time.time()
    elapsed = now - LAST_API_CALL_TIME
    if elapsed < API_INTERVAL:
        wait_time = API_INTERVAL - elapsed
        logger.info(f"Rate limit hit. Waiting for {wait_time:.2f} seconds...")
        time.sleep(wait_time)
    LAST_API_CALL_TIME = time.time()

def get_index_components(index_code):
    """
    模拟获取指数成分股
    实际场景中应调用外部API（如Tushare, AkShare等）
    """
    logger.info(f"Fetching components for index: {index_code}")
    # 模拟数据
    if index_code == "000300.SH":
        return ["600519.SH", "600036.SH", "000858.SZ"] # 示例：茅台、招行、五粮液
    elif index_code == "HSI":
        return ["00700.HK", "09988.HK", "03690.HK"] # 示例：腾讯、阿里、美团
    elif index_code == "000905.SH":
        return ["601012.SH", "002415.SZ"] # 示例：隆基、海康
    return []

def resolve_stock_pool(pool_config):
    """
    解析股票池配置，返回具体的股票代码列表
    支持格式：
    1. 列表: ["600519.SH", "000858.SZ"]
    2. 指数代码字符串: "000300.SH" (自动获取成分股)
    3. 混合列表: ["000300.SH", "600519.SH"] (指数自动展开)
    """
    final_pool = set()
    
    if isinstance(pool_config, str):
        # 单个字符串，假设是指数代码或单个股票
        # 简单判断：如果是指数代码格式（这里简化判断逻辑）
        if "000300" in pool_config or "HSI" in pool_config or "000905" in pool_config:
             final_pool.update(get_index_components(pool_config))
        else:
             final_pool.add(pool_config)
             
    elif isinstance(pool_config, list):
        for item in pool_config:
            if item in ["000300.SH", "HSI", "000905.SH"]: # 简化的指数识别逻辑
                final_pool.update(get_index_components(item))
            else:
                final_pool.add(item)
    
    return list(final_pool)

def get_strategy_pool(strategy_name, default_config=None):
    """
    获取策略级股票池
    优先级：全局配置 > 策略默认配置
    """
    # 1. 尝试从全局配置获取
    global_pool_config = config.STRATEGY_POOLS.get(strategy_name)
    
    # 2. 如果全局配置存在，使用全局配置；否则使用策略默认配置
    target_config = global_pool_config if global_pool_config is not None else default_config
    
    if target_config is None:
        logger.warning(f"No pool config found for {strategy_name}")
        return []

    return resolve_stock_pool(target_config)

def get_stock_data(stock_code):
    """
    获取股票数据的占位函数
    """
    # TODO: Implement actual data fetching
    return {}

def _fetch_from_tushare(stock_code, start_date, end_date):
    """
    从 Tushare 获取日线数据
    """
    if ts is None:
        logger.warning("Tushare not installed.")
        return None
    
    token = getattr(config, 'TUSHARE_TOKEN', None)
    if not token or token == "YOUR_TUSHARE_TOKEN_HERE":
        logger.warning("Tushare token not configured.")
        return None

    try:
        wait_for_rate_limit() # 在实际调用前检查限流
        pro = ts.pro_api(token)
        # Tushare code format: 600519.SH
        df = pro.daily(ts_code=stock_code, start_date=start_date, end_date=end_date)
        
        if df is None or df.empty:
            return None

        # Tushare returns data in descending order usually, sort by date
        df['trade_date'] = pd.to_datetime(df['trade_date'])
        df.set_index('trade_date', inplace=True)
        df.sort_index(inplace=True)

        # Rename columns to standard format
        rename_map = {
            'open': 'open',
            'close': 'close',
            'high': 'high',
            'low': 'low',
            'vol': 'volume'
        }
        df.rename(columns=rename_map, inplace=True)
        return df[['open', 'close', 'high', 'low', 'volume']]
    except Exception as e:
        logger.error(f"Tushare fetch failed for {stock_code}: {e}")
        return None

def _fetch_from_akshare(stock_code, start_date, end_date):
    """
    从 Akshare 获取日线数据
    """
    try:
        wait_for_rate_limit() # 在实际调用前检查限流
        import akshare as ak
        symbol = stock_code.split('.')[0]
        
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust="qfq")
        if df is None or df.empty:
            return None

        df['日期'] = pd.to_datetime(df['日期'])
        df.set_index('日期', inplace=True)
        
        # 映射列名
        rename_map = {'开盘': 'open', '收盘': 'close', '最高': 'high', '最低': 'low', '成交量': 'volume'}
        df.rename(columns=rename_map, inplace=True)
        
        return df[['open', 'close', 'high', 'low', 'volume']]
    except ImportError:
        logger.warning("Akshare not installed.")
        return None
    except Exception as e:
        logger.error(f"Akshare fetch failed for {stock_code}: {e}")
        return None

def get_stock_history(stock_code, period='weekly', limit=50):
    """
    获取股票历史K线数据
    :param stock_code: 股票代码，如 "600519.SH"
    :param period: 周期，'daily' 或 'weekly'
    :param limit: 获取的数据条数
    :return: pandas.DataFrame (index=date, columns=[open, close, high, low, volume])
    """
    # 计算日期范围
    end_date_obj = datetime.now()
    # 获取足够多的日线数据以生成周线 (假设一周5个交易日，多取一些余量)
    days_needed = limit * 7 * 2 if period == 'weekly' else limit * 2
    start_date_obj = end_date_obj - timedelta(days=days_needed)
    
    target_start_date = start_date_obj.strftime("%Y%m%d")
    target_end_date = end_date_obj.strftime("%Y%m%d")

    # 1. 尝试从数据库获取数据
    # 为了简单，我们从数据库获取该股票所有 >= target_start_date 的数据
    # 或者获取所有数据，然后合并
    # 这里我们获取从 target_start_date 开始的数据
    db_df = get_daily_data_from_db(stock_code, target_start_date, target_end_date)
    
    fetch_start_date = target_start_date
    need_fetch = False
    
    if db_df is None or db_df.empty:
        need_fetch = True
    else:
        # 检查数据是否足够新
        last_db_date = db_df.index[-1]
        last_db_date_str = last_db_date.strftime("%Y%m%d")
        
        # 如果数据库中最新的日期小于今天的日期，尝试获取增量数据
        if last_db_date_str < target_end_date:
            need_fetch = True
            # 从数据库最新日期的下一天开始获取
            fetch_start_date = (last_db_date + timedelta(days=1)).strftime("%Y%m%d")
            
    new_df = None
    if need_fetch:
        logger.info(f"Fetching new data for {stock_code} from {fetch_start_date} to {target_end_date}")
        
        # 获取数据源优先级配置，默认为 akshare
        sources = getattr(config, 'DATA_SOURCE_PRIORITY', ['akshare', 'tushare'])
        
        for source in sources:
            if source == 'tushare':
                new_df = _fetch_from_tushare(stock_code, fetch_start_date, target_end_date)
            elif source == 'akshare':
                new_df = _fetch_from_akshare(stock_code, fetch_start_date, target_end_date)
                
            if new_df is not None and not new_df.empty:
                logger.info(f"Successfully fetched data for {stock_code} from {source}")
                # 保存到数据库
                save_daily_data(new_df, stock_code, source)
                break
    
    # 合并 DB 数据和新获取的数据
    final_df = pd.DataFrame()
    if db_df is not None and not db_df.empty:
        final_df = pd.concat([final_df, db_df])
    
    if new_df is not None and not new_df.empty:
        # 避免重复，如果 new_df 和 db_df 有重叠（理论上逻辑控制了不重叠，但为了安全）
        final_df = pd.concat([final_df, new_df])
        # 去重，保留最新的
        final_df = final_df[~final_df.index.duplicated(keep='last')]
    
    final_df.sort_index(inplace=True)

    # 如果还是没有数据（API失败且DB为空），使用模拟数据
    if final_df.empty:
        logger.warning(f"All data sources failed for {stock_code}. Using mock data.")
        # 模拟数据生成 (用于演示)
        dates = pd.date_range(end=datetime.now(), periods=limit, freq='W-FRI')
        data = {
            'open': np.random.uniform(100, 200, limit),
            'close': np.random.uniform(100, 200, limit),
            'high': np.random.uniform(100, 200, limit),
            'low': np.random.uniform(100, 200, limit),
            'volume': np.random.randint(10000, 100000, limit)
        }
        # 制造一些符合策略的数据特征
        base_price = 100
        for i in range(limit):
            base_price += np.random.uniform(-2, 5) # 总体向上
            data['close'][i] = base_price
            data['open'][i] = base_price - np.random.uniform(0, 2)
            data['high'][i] = base_price + np.random.uniform(0, 5)
            data['low'][i] = base_price - np.random.uniform(0, 5)
            data['volume'][i] = 50000 + i * 1000 # 成交量递增
            
        final_df = pd.DataFrame(data, index=dates)
        return final_df

    # 数据处理：重采样
    if period == 'weekly':
        # 重采样为周线
        agg_dict = {
            'open': 'first',
            'close': 'last',
            'high': 'max',
            'low': 'min',
            'volume': 'sum'
        }
        # 确保索引是 datetime 类型
        final_df.index = pd.to_datetime(final_df.index)
        final_df = final_df.resample('W').agg(agg_dict).dropna()
    
    return final_df.tail(limit)
