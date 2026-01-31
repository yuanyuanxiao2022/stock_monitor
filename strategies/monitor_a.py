from .base_strategy import BaseStrategy
from log.logger import logger
import yfinance as yf

class MonitorAStrategy(BaseStrategy):
    def __init__(self):
        # 策略级私有配置：专门用于黄金价格监控
        default_config = []  # 黄金监控为主，不需要股票池
        super().__init__("monitor_a", default_pool_config=default_config)

    def check_gold_price(self):
        """
        检查黄金价格是否低于4000美元/盎司
        """
        try:
            # 获取黄金期货价格 (COMEX Gold Futures)
            gold = yf.Ticker("GC=F")
            hist = gold.history(period="1d")
            
            if not hist.empty:
                current_price = hist.iloc[-1]['Close']
                
                logger.info(f"Current Gold Price (GC=F): ${current_price:.2f}")
                
                # 检查价格是否跌破4000
                if current_price < 4000:
                    alert_msg = f"🚨 重大预警：黄金价格跌破重要支撑！\n\n"
                    alert_msg += f"📈 COMEX黄金期货(GC=F)价格已跌破$4,000重要支撑位\n"
                    alert_msg += f"💰 当前价格: ${current_price:.2f}/盎司\n"
                    alert_msg += f"⏰ 时间: {hist.index[-1].strftime('%Y-%m-%d %H:%M:%S')}\n"
                    alert_msg += f"📊 今日波动: ${hist.iloc[-1]['Low']:.2f} - ${hist.iloc[-1]['High']:.2f}\n"
                    alert_msg += f"📈 涨跌: {(current_price - hist.iloc[-1]['Open']):+.2f} ({((current_price - hist.iloc[-1]['Open'])/hist.iloc[-1]['Open']*100):+.2f}%)"

                    logger.warning(f"Gold price ${current_price:.2f} is below $4,000 threshold!")
                    self.notify("🚨 黄金价格跌破$4,000重要支撑位", alert_msg)
                    return True
                else:
                    logger.info(f"Gold price ${current_price:.2f} is above $4,000 threshold.")
                    return False
            else:
                logger.error("Failed to retrieve gold price data")
                return False
                
        except Exception as e:
            logger.error(f"Error checking gold price: {e}")
            return False

    def run(self):
        logger.info(f"Running MonitorAStrategy for gold price monitoring")
        
        # 检查黄金价格
        self.check_gold_price()
        
