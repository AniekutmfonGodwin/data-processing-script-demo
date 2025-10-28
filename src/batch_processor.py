"""Batch processor module for handling large-scale data processing operations."""

import logging
import time
from typing import Any, Dict, List, Optional, Union

from .config import BATCH_SIZE, MAX_RETRIES, RETRY_DELAY
from .exceptions import BatchProcessingError, ItemProcessingError, ValidationError


class BatchProcessor:
    """
    A robust batch processor for handling data processing operations with retry logic.
    
    This class processes data in configurable batch sizes, handles individual item failures
    gracefully, and provides comprehensive retry mechanisms for transient failures.
    """
    
    def __init__(self, batch_size: int = BATCH_SIZE, max_retries: int = MAX_RETRIES, 
                 retry_delay: float = RETRY_DELAY) -> None:
        """
        Initialize the BatchProcessor with configuration parameters.
        
        Args:
            batch_size: Number of items to process in each batch
            max_retries: Maximum number of retry attempts for failed items
            retry_delay: Base delay in seconds between retry attempts
        """
        self.batch_size = batch_size
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Initialize logging
        self.logger = logging.getLogger(__name__)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        
        # Track processing statistics
        self.stats = {
            'total_processed': 0,
            'successful': 0,
            'failed': 0,
            'retries_attempted': 0
        }
    
    def process_batches(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process a list of data items in batches with error handling and retry logic.
        
        Args:
            data: List of dictionaries containing data to process
            
        Returns:
            Dictionary containing processing results and statistics
            
        Raises:
            BatchProcessingError: When the entire batch processing operation fails
            ValidationError: When input data validation fails
        """
        if not isinstance(data, list):
            raise ValidationError("Input data must be a list")
        
        if not data:
            self.logger.warning("Empty dataset provided for processing")
            return self._get_results()
        
        self.logger.info(f"Starting batch processing of {len(data)} items in batches of {self.batch_size}")
        
        failed_items = []
        
        try:
            # Process data in chunks
            for batch_index in range(0, len(data), self.batch_size):
                batch = data[batch_index:batch_index + self.batch_size]
                batch_number = (batch_index // self.batch_size) + 1
                
                self.logger.info(f"Processing batch {batch_number} with {len(batch)} items")
                
                batch_failed = self._process_batch(batch, batch_number)
                failed_items.extend(batch_failed)
                
        except Exception as e:
            self.logger.error(f"Critical error during batch processing: {str(e)}")
            raise BatchProcessingError("Batch processing failed", original_exception=e)
        
        # Process failed items with retry logic
        if failed_items:
            self.logger.info(f"Retrying {len(failed_items)} failed items")
            final_failures = self._retry_failed_items(failed_items)
            self.stats['failed'] = len(final_failures)
        
        results = self._get_results()
        self.logger.info(f"Batch processing completed. Success: {results['successful']}, Failed: {results['failed']}")
        
        return results
    
    def _process_batch(self, batch: List[Dict[str, Any]], batch_number: int) -> List[Dict[str, Any]]:
        """
        Process a single batch of items.
        
        Args:
            batch: List of items in the current batch
            batch_number: Sequential number of the current batch
            
        Returns:
            List of items that failed processing
        """
        failed_items = []
        
        for item in batch:
            try:
                self._process_single_item(item)
                self.stats['successful'] += 1
                
            except ItemProcessingError as e:
                self.logger.warning(f"Item processing failed: {e}")
                failed_items.append(item)
                
            except Exception as e:
                self.logger.error(f"Unexpected error processing item {item.get('id', 'unknown')}: {e}")
                failed_items.append(item)
            
            finally:
                self.stats['total_processed'] += 1
        
        return failed_items
    
    def _process_single_item(self, item: Dict[str, Any]) -> None:
        """
        Process a single data item with validation and business logic.
        
        Args:
            item: Dictionary containing item data
            
        Raises:
            ItemProcessingError: When item processing fails
            ValidationError: When item validation fails
        """
        # Validate required fields
        if not isinstance(item, dict):
            raise ValidationError("Item must be a dictionary")
        
        if 'id' not in item:
            raise ValidationError("Item missing required 'id' field", field_name='id')
        
        item_id = str(item['id'])
        
        # Simulate processing logic that might fail
        # In a real implementation, this would contain actual business logic
        if item_id.startswith('error'):
            raise ItemProcessingError(f"Simulated processing error for item {item_id}", item_id=item_id)
        
        # Simulate processing time
        time.sleep(0.01)
        
        self.logger.debug(f"Successfully processed item {item_id}")
    
    def _retry_failed_items(self, failed_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Retry processing of failed items with exponential backoff.
        
        Args:
            failed_items: List of items that failed initial processing
            
        Returns:
            List of items that failed all retry attempts
        """
        final_failures = []
        
        for item in failed_items:
            item_id = str(item.get('id', 'unknown'))
            retry_count = 0
            
            while retry_count < self.max_retries:
                try:
                    retry_count += 1
                    self.stats['retries_attempted'] += 1
                    
                    # Exponential backoff delay
                    delay = self.retry_delay * (2 ** (retry_count - 1))
                    time.sleep(delay)
                    
                    self.logger.info(f"Retry attempt {retry_count}/{self.max_retries} for item {item_id}")
                    
                    self._process_single_item(item)
                    self.stats['successful'] += 1
                    self.logger.info(f"Item {item_id} succeeded on retry {retry_count}")
                    break
                    
                except (ItemProcessingError, ValidationError) as e:
                    self.logger.warning(f"Retry {retry_count} failed for item {item_id}: {e}")
                    
                    if retry_count == self.max_retries:
                        self.logger.error(f"Item {item_id} failed all {self.max_retries} retry attempts")
                        final_failures.append(item)
                        
                except Exception as e:
                    self.logger.error(f"Unexpected error during retry for item {item_id}: {e}")
                    final_failures.append(item)
                    break
        
        return final_failures
    
    def _get_results(self) -> Dict[str, Any]:
        """
        Get processing results and statistics.
        
        Returns:
            Dictionary containing processing statistics and results
        """
        return {
            'total_processed': self.stats['total_processed'],
            'successful': self.stats['successful'],
            'failed': self.stats['failed'],
            'retries_attempted': self.stats['retries_attempted'],
            'success_rate': (self.stats['successful'] / max(self.stats['total_processed'], 1)) * 100
        }
    
    def reset_stats(self) -> None:
        """Reset processing statistics for a new batch run."""
        self.stats = {
            'total_processed': 0,
            'successful': 0,
            'failed': 0,
            'retries_attempted': 0
        }