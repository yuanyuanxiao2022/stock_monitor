from .base_strategy import BaseStrategy
from utils.data_utils import get_stock_history
from message.sender import sender
from log.logger import logger
import pandas as pd

class WeekBreakthroughStrategy(BaseStrategy):
    def __init__(self):
        # 默认监控一些典型股票，实际使用时可通过配置覆盖
        default_config = ["600519.SH", "000858.SZ", "601012.SH"]
        super().__init__("week_breakthrough", default_pool_config=default_config)

    def run(self):
        logger.info(f"Running WeekBreakthroughStrategy on pool: {self.stock_pool}")
        for stock in self.stock_pool:
            try:
                self.check_stock(stock)
            except Exception as e:
                logger.error(f"Error checking {stock}: {e}")

    def check_stock(self, stock):
        # 获取参数配置
        ma_short = self.get_param('ma_short', 5)
        ma_long = self.get_param('ma_long', 20)
        
        # 获取周线数据，至少需要 ma_long + 5 周来计算均线和前值
        limit = ma_long + 10
        df = get_stock_history(stock, period='weekly', limit=limit)
        if df is None or len(df) < ma_long + 2:
            logger.warning(f"Not enough data for {stock}")
            return

        # 计算均线
        df['MA_SHORT'] = df['close'].rolling(window=ma_short).mean()
        df['MA_LONG'] = df['close'].rolling(window=ma_long).mean()
        
        # 获取最新一周和上一周的数据
        curr = df.iloc[-1]
        prev = df.iloc[-2]
        prev2 = df.iloc[-3]

        # 信号判断
        signals = []
        
        # 1. 周线多头排列 (MA_SHORT > MA_LONG)
        is_bullish_alignment = curr['MA_SHORT'] > curr['MA_LONG']
        
        # 2. 均线金叉 (本周MA_SHORT > MA_LONG 且 上周MA_SHORT <= MA_LONG)
        is_golden_cross = (curr['MA_SHORT'] > curr['MA_LONG']) and (prev['MA_SHORT'] <= prev['MA_LONG'])
        if is_golden_cross:
            signals.append(f"{ma_short}周均线金叉")

        # 3. 周线站稳短期均线 (收盘价 > MA_SHORT)
        is_above_ma_short = curr['close'] > curr['MA_SHORT']
        if is_above_ma_short and is_bullish_alignment:
            signals.append(f"站稳{ma_short}周均线且多头排列")

        # 4. 周线平台突破 (突破过去 ma_long 周最高价，不含本周)
        recent_high = df['high'].iloc[-(ma_long+1):-1].max()
        is_breakthrough = curr['close'] > recent_high
        if is_breakthrough:
            signals.append(f"周线平台突破(突破{recent_high:.2f})")

        # 5. 周线连续堆量 (连续3周成交量增加)
        is_volume_up = (curr['volume'] > prev['volume']) and (prev['volume'] > prev2['volume'])
        if is_volume_up:
            signals.append("周线连续堆量")

        # 综合判断
        if (is_bullish_alignment and signals) or is_golden_cross:
            title = f"🚀 选股信号触发: {stock}"
            text = f"**股票代码**: {stock}\n\n" \
                   f"**当前价格**: {curr['close']:.2f}\n\n" \
                   f"**触发信号**:\n" + "\n".join([f"- {s}" for s in signals]) + "\n\n" \
                   f"**技术指标**:\n" \
                   f"- MA{ma_short}: {curr['MA_SHORT']:.2f}\n" \
                   f"- MA{ma_long}: {curr['MA_LONG']:.2f}\n" \
                   f"- 成交量: {curr['volume']:.0f}"
            
            logger.info(f"Signal found for {stock}: {signals}")
            self.notify(title, text)
