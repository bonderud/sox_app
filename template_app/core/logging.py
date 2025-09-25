"""
Central logging utility with request IDs and performance tracking.
"""
import logging
import uuid
import time
from typing import Optional
from core.config import get_config

def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance."""
    config = get_config()
    logging_config = config.get('logging', {})
    
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            logging_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging_config.get('level', 'INFO'))
    
    return logger

def get_request_id() -> str:
    """Generate a unique request ID."""
    return str(uuid.uuid4())[:8]

def log_startup_time(startup_time: float) -> None:
    """Log application startup time."""
    logger = get_logger('startup')
    logger.info(f"Cold start completed in {startup_time*1000:.1f}ms")
    
    if startup_time > 0.3:
        logger.warning(f"Startup time {startup_time*1000:.1f}ms exceeds 300ms target")

class LoggerMixin:
    """Mixin class to add logging capabilities to other classes."""
    
    @property
    def logger(self) -> logging.Logger:
        """Get logger for this class."""
        return get_logger(self.__class__.__name__)
