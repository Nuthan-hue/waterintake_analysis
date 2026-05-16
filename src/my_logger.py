import logging
from datetime import datetime

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

def log_message(message: str):
    logging.info(message)

def log_error(message: str):
    logging.error(message)

# logger = logging.getLogger(__name__)