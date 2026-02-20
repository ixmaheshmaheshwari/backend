
# taqalogging.py
import logging
from datetime import datetime
import os

# Ensure logs directory exists
os.makedirs("../logs", exist_ok=True)

# Get weekday name (e.g., 'mon', 'tue', ...)
weekday = datetime.now().strftime("%a").lower()
log_file_path = f"../logs/taqa_admin_log_{weekday}.log"
# If file exists but is from a previous date, clear it
if os.path.exists(log_file_path):
    mtime = datetime.fromtimestamp(os.path.getmtime(log_file_path)).date()
    if mtime < datetime.now().date():
        open(log_file_path, "w").close()  # truncate

# Configure logger
log = logging.getLogger("taqalogger")
log.setLevel(logging.INFO)

# Prevent duplicate handlers in case of re-import
if not log.handlers:
    file_handler = logging.FileHandler(log_file_path, mode="a")
    file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    if  os.getenv('SCHEDULE_JOBS'):
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        log.addHandler(console_handler)

    log.addHandler(file_handler)

