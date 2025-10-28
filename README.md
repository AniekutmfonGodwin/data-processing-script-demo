# Batch Data Processor

A production-ready Python module for processing data in configurable batches with robust error handling, retry logic, and comprehensive logging.

## Features

- Configurable batch processing with size limits
- Intelligent retry mechanism for failed items
- Comprehensive error handling with custom exceptions
- Structured logging for operations and debugging
- Type-safe implementation with proper type hints
- Full test coverage with pytest

## Project Structure

```
batch-processor/
├── src/
│   ├── __init__.py
│   ├── batch_processor.py      # Main BatchProcessor class
│   ├── exceptions.py           # Custom exception classes
│   └── config.py              # Configuration constants
├── tests/
│   ├── __init__.py
│   ├── test_batch_processor.py # Comprehensive test suite
│   └── conftest.py            # Pytest fixtures
├── requirements.txt           # Project dependencies
└── README.md                 # This file
```

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```python
from src.batch_processor import BatchProcessor

# Sample data
data = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
    {"id": 3, "name": "Charlie", "email": "charlie@example.com"}
]

# Process data in batches
processor = BatchProcessor()
results = processor.process_batches(data)

print(f"Successfully processed: {results['successful']}")
print(f"Failed items: {results['failed']}")
```

## Running Tests

Execute the test suite with coverage reporting:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_batch_processor.py -v
```

## Configuration

Modify `src/config.py` to adjust processing parameters:

- `BATCH_SIZE`: Number of items per batch (default: 10)
- `MAX_RETRIES`: Maximum retry attempts for failed items (default: 3)
- `RETRY_DELAY`: Seconds between retry attempts (default: 1)

## Error Handling

The module includes custom exceptions for different failure scenarios:

- `BatchProcessingError`: General batch processing failures
- `ItemProcessingError`: Individual item processing failures
- `ValidationError`: Data validation failures

All errors are logged with contextual information for debugging and monitoring.

## Design Decisions

- **Batch Processing**: Processes items in configurable batches to optimize memory usage and enable parallel processing
- **Retry Logic**: Implements exponential backoff with configurable retry limits
- **Error Isolation**: Failed items don't prevent processing of successful items
- **Comprehensive Logging**: All operations logged for production monitoring
- **Type Safety**: Full type hints for better IDE support and runtime validation
- **Separation of Concerns**: Configuration, exceptions, and core logic in separate modules
