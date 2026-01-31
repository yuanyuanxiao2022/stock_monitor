class StockMonitorException(Exception):
    pass

class DataFetchError(StockMonitorException):
    pass

class StrategyError(StockMonitorException):
    pass
