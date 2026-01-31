import time
from functools import wraps
from log.logger import logger

def time_execution(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        logger.debug(f"Function {func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper

class Debugger:
    @staticmethod
    def log_memory_usage():
        # Placeholder for memory usage logging
        pass
