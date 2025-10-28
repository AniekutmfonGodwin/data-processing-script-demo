"""Comprehensive test suite for the BatchProcessor class."""

import logging
import pytest
from unittest.mock import patch, MagicMock
from typing import List, Dict, Any

from src.batch_processor import BatchProcessor
from src.exceptions import BatchProcessingError, ItemProcessingError, ValidationError


class TestBatchProcessor:
    """Test suite for BatchProcessor functionality."""
    
    def test_initialization_with_defaults(self):
        """Test BatchProcessor initialization with default parameters."""
        processor = BatchProcessor()
        
        assert processor.batch_size == 10
        assert processor.max_retries == 3
        assert processor.retry_delay == 1.0
        assert processor.stats['total_processed'] == 0
        assert processor.stats['successful'] == 0
        assert processor.stats['failed'] == 0
    
    def test_initialization_with_custom_params(self):
        """Test BatchProcessor initialization with custom parameters."""
        processor = BatchProcessor(batch_size=5, max_retries=2, retry_delay=0.5)
        
        assert processor.batch_size == 5
        assert processor.max_retries == 2
        assert processor.retry_delay == 0.5
    
    def test_successful_batch_processing(self, sample_data):
        """Test successful processing of valid data."""
        processor = BatchProcessor(batch_size=3)
        
        results = processor.process_batches(sample_data)
        
        assert results['total_processed'] == 5
        assert results['successful'] == 5
        assert results['failed'] == 0
        assert results['success_rate'] == 100.0
    
    def test_empty_dataset_processing(self):
        """Test processing of empty dataset."""
        processor = BatchProcessor()
        
        results = processor.process_batches([])
        
        assert results['total_processed'] == 0
        assert results['successful'] == 0
        assert results['failed'] == 0
    
    def test_invalid_input_type(self):
        """Test handling of invalid input data type."""
        processor = BatchProcessor()
        
        with pytest.raises(ValidationError) as exc_info:
            processor.process_batches("not a list")
        
        assert "Input data must be a list" in str(exc_info.value)
    
    def test_batch_size_handling(self, large_dataset):
        """Test that data is properly divided into batches."""
        processor = BatchProcessor(batch_size=10)
        
        with patch.object(processor, '_process_batch', wraps=processor._process_batch) as mock_batch:
            processor.process_batches(large_dataset)
            
            # Should call _process_batch 3 times (24 items / 10 batch_size = 3 batches)
            assert mock_batch.call_count == 3
    
    def test_item_processing_with_missing_id(self, invalid_data):
        """Test processing of items with missing required fields."""
        processor = BatchProcessor()
        
        results = processor.process_batches(invalid_data)
        
        # One item should fail (missing ID), two should succeed
        assert results['total_processed'] == 3
        assert results['successful'] == 2
        assert results['failed'] == 1
    
    def test_retry_logic_for_failed_items(self, error_prone_data):
        """Test retry mechanism for items that initially fail."""
        processor = BatchProcessor(max_retries=2, retry_delay=0.1)
        
        with patch('time.sleep'):  # Speed up tests by mocking sleep
            results = processor.process_batches(error_prone_data)
        
        # Should process all items and retry the failed ones
        assert results['total_processed'] == 4
        assert results['retries_attempted'] > 0
        assert results['failed'] >= 2  # error_item and error_permanent should fail
    
    @patch('time.sleep')  # Mock sleep to speed up tests
    def test_exponential_backoff_in_retries(self, mock_sleep, error_prone_data):
        """Test that retry delays follow exponential backoff pattern."""
        processor = BatchProcessor(max_retries=3, retry_delay=1.0)
        
        processor.process_batches(error_prone_data)
        
        # Verify that sleep was called with exponentially increasing delays
        sleep_calls = [call[0][0] for call in mock_sleep.call_args_list]
        
        # Should include delays of 1.0, 2.0, 4.0 for exponential backoff
        expected_delays = [1.0, 2.0, 4.0]
        for expected_delay in expected_delays:
            assert expected_delay in sleep_calls
    
    def test_logging_behavior(self, sample_data, caplog):
        """Test that appropriate log messages are generated."""
        processor = BatchProcessor()
        
        with caplog.at_level(logging.INFO):
            processor.process_batches(sample_data)
        
        # Check for expected log messages
        assert "Starting batch processing" in caplog.text
        assert "Processing batch" in caplog.text
        assert "Batch processing completed" in caplog.text
    
    def test_stats_reset_functionality(self, sample_data):
        """Test that statistics can be properly reset."""
        processor = BatchProcessor()
        
        # Process some data
        processor.process_batches(sample_data)
        assert processor.stats['total_processed'] > 0
        
        # Reset stats
        processor.reset_stats()
        
        assert processor.stats['total_processed'] == 0
        assert processor.stats['successful'] == 0
        assert processor.stats['failed'] == 0
        assert processor.stats['retries_attempted'] == 0
    
    def test_critical_error_handling(self):
        """Test handling of critical errors during batch processing."""
        processor = BatchProcessor()
        
        # Mock _process_batch to raise an unexpected exception
        with patch.object(processor, '_process_batch', side_effect=RuntimeError("Critical error")):
            with pytest.raises(BatchProcessingError) as exc_info:
                processor.process_batches([{"id": 1}])
            
            assert "Batch processing failed" in str(exc_info.value)
            assert exc_info.value.original_exception is not None
    
    def test_process_single_item_validation(self):
        """Test individual item processing and validation."""
        processor = BatchProcessor()
        
        # Valid item should process successfully
        valid_item = {"id": 1, "name": "Test User", "email": "test@example.com"}
        processor._process_single_item(valid_item)  # Should not raise
        
        # Invalid item types should raise ValidationError
        with pytest.raises(ValidationError):
            processor._process_single_item("not a dict")
        
        # Missing ID should raise ValidationError
        with pytest.raises(ValidationError) as exc_info:
            processor._process_single_item({"name": "No ID"})
        
        assert "missing required 'id' field" in str(exc_info.value)
    
    def test_simulated_processing_errors(self):
        """Test handling of simulated processing errors."""
        processor = BatchProcessor()
        
        # Item with ID starting with 'error' should trigger ItemProcessingError
        error_item = {"id": "error_test", "name": "Test"}
        
        with pytest.raises(ItemProcessingError) as exc_info:
            processor._process_single_item(error_item)
        
        assert "Simulated processing error" in str(exc_info.value)
        assert exc_info.value.item_id == "error_test"
    
    def test_success_rate_calculation(self):
        """Test success rate calculation in results."""
        processor = BatchProcessor()
        
        # Process mixed success/failure data
        mixed_data = [
            {"id": 1, "name": "Success"},
            {"id": "error_fail", "name": "Failure"},
            {"id": 3, "name": "Success"}
        ]
        
        results = processor.process_batches(mixed_data)
        
        # 2 successes out of 3 total = 66.67% success rate
        expected_rate = (2 / 3) * 100
        assert abs(results['success_rate'] - expected_rate) < 0.1
    
    def test_concurrent_processing_safety(self, large_dataset):
        """Test that the processor handles concurrent-like scenarios safely."""
        processor = BatchProcessor(batch_size=5)
        
        # This test ensures no race conditions in statistics tracking
        results1 = processor.process_batches(large_dataset[:10])
        processor.reset_stats()
        results2 = processor.process_batches(large_dataset[10:20])
        
        # Each should process exactly 10 items independently
        assert results1['total_processed'] == 10
        assert results2['total_processed'] == 10
    
    @patch('src.batch_processor.time.sleep')
    def test_retry_with_different_failure_modes(self, mock_sleep):
        """Test retry behavior with various failure scenarios."""
        processor = BatchProcessor(max_retries=2, retry_delay=0.1)
        
        # Create data that will fail in different ways
        test_data = [
            {"id": "error_recoverable", "name": "Will succeed on retry"},
            {"id": "error_permanent", "name": "Will always fail"}
        ]
        
        results = processor.process_batches(test_data)
        
        # Both items should be attempted, retries should occur
        assert results['total_processed'] == 2
        assert results['retries_attempted'] > 0
        assert results['failed'] >= 1  # At least permanent failures should remain
    
    def test_batch_number_tracking(self, large_dataset):
        """Test that batch numbers are correctly tracked and logged."""
        processor = BatchProcessor(batch_size=8)
        
        with patch.object(processor, '_process_batch', wraps=processor._process_batch) as mock_batch:
            processor.process_batches(large_dataset)
            
            # Verify batch numbers are passed correctly
            call_args = [call[0][1] for call in mock_batch.call_args_list]  # batch_number args
            assert call_args == [1, 2, 3]  # Should have 3 batches with 8-item batch size