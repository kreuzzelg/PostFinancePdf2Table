"""
Logger-Konfiguration für PostFinance PDF Handler
"""
import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logger(name: str = "PostFinancePdfHandler", level: int = logging.INFO) -> logging.Logger:
    """
    Richtet den Logger mit Console- und File-Output ein.

    Args:
        name: Name des Loggers
        level: Log-Level (default: INFO)

    Returns:
        Konfigurierter Logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Verhindere doppelte Handler
    if logger.handlers:
        return logger

    # Format für Log-Nachrichten
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    log_dir = Path(__file__).parent.parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)

    log_filename = f"postfinance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    log_file = log_dir / log_filename

    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # File: Alle Details
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.info(f"Logger initialisiert. Log-Datei: {log_file}")

    return logger


# Globaler Logger für das Projekt
logger = setup_logger()
