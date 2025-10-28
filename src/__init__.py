"""Batch processor package for robust data processing operations."""

__version__ = "1.0.0"
__author__ = "Senior Backend Engineer"

from .batch_processor import BatchProcessor
from .exceptions import BatchProcessingError, ItemProcessingError, ValidationError

__all__ = [
    "BatchProcessor",
    "BatchProcessingError", 
    "ItemProcessingError",
    "ValidationError"
]