"""Configuration constants for batch processing operations."""

from typing import Final

# Batch processing configuration
BATCH_SIZE: Final[int] = 10
MAX_RETRIES: Final[int] = 3
RETRY_DELAY: Final[float] = 1.0  # seconds

# Logging configuration
LOG_FORMAT: Final[str] = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL: Final[str] = "INFO"

# Processing timeouts (in seconds)
ITEM_TIMEOUT: Final[float] = 30.0
BATCH_TIMEOUT: Final[float] = 300.0