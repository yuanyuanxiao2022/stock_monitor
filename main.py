import os
import sys
from log.logger import logger
from scheduler.scheduler import start_scheduler

def main():
    logger.info("Starting Stock Monitor...")
    try:
        start_scheduler()
    except KeyboardInterrupt:
        logger.info("Stock Monitor stopped by user.")
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
