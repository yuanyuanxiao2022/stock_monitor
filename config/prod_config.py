class ProdConfig:
    DEBUG = False
    LOG_LEVEL = "INFO"
    # 策略级股票池配置
    STRATEGY_POOLS = {
        "week_low_suck": ["000300.SH"],
        "monitor_a": ["HSI"],
        "monitor_b": ["000905.SH", "000002.SH"]
    }
