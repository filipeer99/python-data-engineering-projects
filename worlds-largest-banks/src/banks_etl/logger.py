"""Progress logging to a text file."""

from datetime import datetime

from banks_etl.config import LOG_FILE


def log_progress(message, log_file=LOG_FILE):
    """Append '<timestamp> : <message>' as a new line in the log file."""
    timestamp = datetime.now().strftime("%Y-%h-%d-%H:%M:%S")
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a") as f:
        f.write(f"{timestamp} : {message}\n")
