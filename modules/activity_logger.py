import os
import logging
from logging.handlers import RotatingFileHandler

# Path to the plugin directory
PLUGIN_DIR = os.path.dirname(__file__)
LOG_FILE = os.path.join(PLUGIN_DIR, 'activity.log')

# Configure logging
MAX_BYTES = 1024 * 1024 # 1 MB
BACKUP_COUNT = 5 # Keep 5 backup log files

logger = logging.getLogger('simpbb_kudus_activity')
logger.setLevel(logging.INFO)

# Create a rotating file handler
handler = RotatingFileHandler(LOG_FILE, maxBytes=MAX_BYTES, backupCount=BACKUP_COUNT)
handler.setFormatter(logging.Formatter('[%(asctime)s] [%(levelname)s] %(message)s'))
logger.addHandler(handler)

def log_activity(activity_type, username, details=""):
    """Logs an activity to the activity.log file."""
    logger.info(f"[{activity_type}] User: {username} - {details}")

def log_login(username, role):
    """Logs a successful user login."""
    log_activity("LOGIN", username, f"Successfully logged in as {role}")

