from .base_strategy import BaseStrategy
from log.logger import logger

class MonitorBStrategy(BaseStrategy):
    def __init__(self):
        # 策略级私有配置：默认监控中证500 + 示例全A股
        default_config = ["000905.SH", "000002.SH"]
        super().__init__("monitor_b", default_pool_config=default_config)

    def run(self):
        logger.info(f"Running MonitorBStrategy on pool: {self.stock_pool}")
        # TODO: Implement strategy logic
