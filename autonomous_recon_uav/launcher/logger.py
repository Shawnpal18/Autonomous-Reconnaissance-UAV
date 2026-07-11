import os
import logging
from datetime import datetime
from typing import Optional

class RCSLogger:
    """Manages file and stdout logging."""
    _logger: Optional[logging.Logger] = None

    @classmethod
    def setup_logger(cls, project_root: str) -> logging.Logger:
        if cls._logger is not None:
            return cls._logger
        log_dir = os.path.join(project_root, "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, f"rcs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        logger = logging.getLogger("RCS")
        logger.setLevel(logging.DEBUG)
        fmt = logging.Formatter('[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d]: %(message)s')
        
        for handler in [logging.FileHandler(log_file, encoding="utf-8"), logging.StreamHandler()]:
            handler.setFormatter(fmt)
            logger.addHandler(handler)
            
        cls._logger = logger
        return logger

    @classmethod
    def get_logger(cls) -> logging.Logger:
        return cls._logger if cls._logger is not None else logging.getLogger("RCS")
