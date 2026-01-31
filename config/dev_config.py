class DevConfig:
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    
    # 数据源配置
    # 可选值: "tushare", "akshare"
    # 优先级列表，如果第一个失败则尝试第二个
    DATA_SOURCE_PRIORITY = ["tushare", "akshare"]
    
    # Tushare Token (请替换为实际Token)
    # 注册地址: https://tushare.pro/
    TUSHARE_TOKEN = "c7685897e57b76b9bb8514ee744608bffbf36fa2c4b57ed771575787"

    # 策略级股票池配置
    # 这里只配置 week_low_suck，覆盖其默认的沪深300配置
    # monitor_a 和 monitor_b 将使用策略内部定义的默认配置
    STRATEGY_POOLS = {
        "week_low_suck": [
            "300308.SZ",  # 中际旭创
            "300383.SZ",  # 新易盛
            "300394.SZ",  # 天孚通信
            "600487.SH",  # 亨通光电
            "688004.SH",  # 澜起科技
            "601869.SH"   # 长飞光纤
        ], # 光通信板块股票，覆盖默认配置
        "monitor_a": [],  # monitor_a现在主要用于黄金监控，不需要股票池
    }

    # 策略参数配置
    STRATEGY_CONFIG = {
        "week_breakthrough": {
            "ma_short": 5,
            "ma_long": 20,
            # 可扩展其他参数，如 volume_threshold 等
        }
    }
