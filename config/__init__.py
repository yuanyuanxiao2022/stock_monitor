from .dev_config import DevConfig
from .prod_config import ProdConfig
import os

env = os.getenv("ENV", "dev")

if env == "prod":
    config = ProdConfig
else:
    config = DevConfig
