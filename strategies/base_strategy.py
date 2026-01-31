from abc import ABC, abstractmethod
from utils.data_utils import get_strategy_pool
from log.logger import logger
from config import config
from message.sender import sender

class BaseStrategy(ABC):
    def __init__(self, strategy_name, default_pool_config=None):
        self.strategy_name = strategy_name
        # 获取最终的股票池，优先使用全局配置，没有则使用 default_pool_config
        self.stock_pool = get_strategy_pool(strategy_name, default_pool_config)
        # 加载策略专属配置
        self.strategy_config = getattr(config, 'STRATEGY_CONFIG', {}).get(strategy_name, {})

    def get_param(self, key, default=None):
        """获取策略参数，优先从策略配置获取，否则使用默认值"""
        return self.strategy_config.get(key, default)

    def notify(self, title, text):
        """发送通知，支持简单的模板处理（未来可扩展）"""
        # 这里可以添加模板处理逻辑
        sender.send_markdown(title, text)

    @abstractmethod
    def run(self):
        pass

    def execute(self):
        logger.info(f"Executing strategy: {self.strategy_name}")
        if not self.stock_pool:
            logger.warning(f"Strategy {self.strategy_name} has empty stock pool.")
            return

        try:
            self.run()
        except Exception as e:
            logger.error(f"Error executing strategy {self.strategy_name}: {e}")
