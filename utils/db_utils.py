import sqlite3
import pandas as pd
import os
from datetime import datetime
from log.logger import logger

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'stock_data.db')

def init_db():
    """初始化数据库表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建日线数据表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stock_daily_data (
        stock_code TEXT,
        trade_date TEXT,
        open REAL,
        close REAL,
        high REAL,
        low REAL,
        volume REAL,
        source TEXT,
        updated_at TEXT,
        PRIMARY KEY (stock_code, trade_date)
    )
    ''')
    
    conn.commit()
    conn.close()

def save_daily_data(df, stock_code, source='unknown'):
    """
    保存日线数据到数据库
    :param df: DataFrame, index为datetime类型的trade_date, columns包含 open, close, high, low, volume
    :param stock_code: 股票代码
    :param source: 数据来源
    """
    if df is None or df.empty:
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    data_to_insert = []
    for date, row in df.iterrows():
        date_str = date.strftime("%Y-%m-%d")
        data_to_insert.append((
            stock_code,
            date_str,
            row['open'],
            row['close'],
            row['high'],
            row['low'],
            row['volume'],
            source,
            now
        ))
    
    try:
        cursor.executemany('''
        INSERT OR REPLACE INTO stock_daily_data 
        (stock_code, trade_date, open, close, high, low, volume, source, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', data_to_insert)
        conn.commit()
        logger.debug(f"Saved {len(data_to_insert)} records for {stock_code} to DB")
    except Exception as e:
        logger.error(f"Failed to save data to DB: {e}")
    finally:
        conn.close()

def get_daily_data_from_db(stock_code, start_date, end_date):
    """
    从数据库获取日线数据
    :param stock_code: 股票代码
    :param start_date: 开始日期字符串 YYYYMMDD
    :param end_date: 结束日期字符串 YYYYMMDD
    :return: DataFrame or None
    """
    conn = sqlite3.connect(DB_PATH)
    
    # 转换日期格式以匹配数据库存储格式 (YYYY-MM-DD)
    start_date_fmt = f"{start_date[:4]}-{start_date[4:6]}-{start_date[6:]}"
    end_date_fmt = f"{end_date[:4]}-{end_date[4:6]}-{end_date[6:]}"
    
    query = '''
    SELECT trade_date, open, close, high, low, volume 
    FROM stock_daily_data 
    WHERE stock_code = ? AND trade_date >= ? AND trade_date <= ?
    ORDER BY trade_date ASC
    '''
    
    try:
        df = pd.read_sql_query(query, conn, params=(stock_code, start_date_fmt, end_date_fmt))
        if not df.empty:
            df['trade_date'] = pd.to_datetime(df['trade_date'])
            df.set_index('trade_date', inplace=True)
        return df
    except Exception as e:
        logger.error(f"Failed to read data from DB: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

# 初始化数据库
init_db()
