"""Custom exceptions for batch processing operations."""


class BatchProcessingError(Exception):
    """Raised when batch processing encounters an unrecoverable error."""
    
    def __init__(self, message: str, batch_index: int = None, original_exception: Exception = None):
        super().__init__(message)
        self.batch_index = batch_index
        self.original_exception = original_exception


class ItemProcessingError(Exception):
    """Raised when processing of an individual item fails."""
    
    def __init__(self, message: str, item_id: str = None, retry_count: int = 0, original_exception: Exception = None):
        super().__init__(message)
        self.item_id = item_id
        self.retry_count = retry_count
        self.original_exception = original_exception


class ValidationError(Exception):
    """Raised when data validation fails during processing."""
    
    def __init__(self, message: str, field_name: str = None, field_value: str = None):
        super().__init__(message)
        self.field_name = field_name
        self.field_value = field_value