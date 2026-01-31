import time
import schedule
from log.logger import logger
from strategies.week_low_suck import WeekLowSuckStrategy
from strategies.monitor_a import MonitorAStrategy
from strategies.monitor_b import MonitorBStrategy
from strategies.week_breakthrough_strategy import WeekBreakthroughStrategy

class StrategyScheduler:
    def __init__(self):
        self.strategies = {}
        self.jobs = []

    def register_strategy(self, strategy_instance, cron_time=None, interval_minutes=None):
        """
        注册策略
        :param strategy_instance: 策略实例
        :param cron_time: 每天执行时间，如 "09:30"
        :param interval_minutes: 执行间隔分钟数
        """
        name = strategy_instance.strategy_name
        self.strategies[name] = strategy_instance
        
        if cron_time:
            job = schedule.every().day.at(cron_time).do(strategy_instance.execute)
            self.jobs.append(job)
            logger.info(f"Registered strategy {name} at {cron_time}")
        elif interval_minutes:
            job = schedule.every(interval_minutes).minutes.do(strategy_instance.execute)
            self.jobs.append(job)
            logger.info(f"Registered strategy {name} every {interval_minutes} minutes")
        else:
            logger.warning(f"Strategy {name} registered without schedule (manual only)")

    def run_all(self):
        """手动运行所有策略"""
        logger.info("Manually running all strategies...")
        for name, strategy in self.strategies.items():
            strategy.execute()

    def start(self):
        """启动调度器"""
        logger.info("Scheduler started.")
        while True:
            schedule.run_pending()
            time.sleep(1)

def start_scheduler():
    scheduler = StrategyScheduler()
    
    # 注册策略
    # 示例：不同策略不同时间运行
    scheduler.register_strategy(WeekLowSuckStrategy(), cron_time="14:00")  # 修改为每天下午2点执行
    scheduler.register_strategy(MonitorAStrategy(), cron_time="10:00")
    scheduler.register_strategy(MonitorBStrategy(), cron_time="14:30")
    
    # 周线突破策略，每周五收盘后运行，或者每天收盘后运行
    scheduler.register_strategy(WeekBreakthroughStrategy(), cron_time="15:10")
    
    # 启动时运行一次所有策略用于测试 (可选)
    # scheduler.run_all()
    
    scheduler.start()

if __name__ == "__main__":
    start_scheduler()
