"""
Example usage of BatchProcessor for real-world database operations.

This demonstrates how the BatchProcessor could be extended for production use cases
like ETL operations, data migration, or bulk API calls.
"""

from typing import List, Dict, Any, Optional
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.batch_processor import BatchProcessor
from src.exceptions import ItemProcessingError


class DatabaseBatchProcessor(BatchProcessor):
    """
    Extended BatchProcessor for database operations.
    
    This shows how the base BatchProcessor can be customized for specific
    use cases while maintaining the same error handling and retry patterns.
    """
    
    def __init__(self, connection_string: Optional[str] = None, **kwargs):
        """
        Initialize with database connection parameters.
        
        Args:
            connection_string: Database connection string (simulated)
            **kwargs: Additional BatchProcessor arguments
        """
        super().__init__(**kwargs)
        self.connection_string = connection_string
        self.logger.info(f"DatabaseBatchProcessor initialized with connection: {connection_string}")
    
    def _process_single_item(self, item: Dict[str, Any]) -> None:
        """
        Override to implement database-specific processing logic.
        
        In a real implementation, this would:
        1. Validate the record against database schema
        2. Transform data as needed
        3. Execute database insert/update/upsert
        4. Handle database-specific errors (connection timeouts, constraint violations)
        """
        # Call parent validation first
        super()._process_single_item(item)
        
        # Simulate database operations
        self._validate_database_record(item)
        self._execute_database_operation(item)
        
        self.logger.debug(f"Successfully persisted record {item['id']} to database")
    
    def _validate_database_record(self, item: Dict[str, Any]) -> None:
        """Validate record against database constraints."""
        item_id = str(item['id'])
        
        # Simulate database constraint validations
        if 'email' in item and '@' not in item.get('email', ''):
            raise ItemProcessingError(f"Invalid email format for record {item_id}", item_id=item_id)
        
        # Simulate foreign key constraint checking
        if item_id.startswith('fk_error'):
            raise ItemProcessingError(f"Foreign key constraint violation for record {item_id}", item_id=item_id)
    
    def _execute_database_operation(self, item: Dict[str, Any]) -> None:
        """Simulate database insert/update operation."""
        item_id = str(item['id'])
        
        # Simulate database connection issues (transient errors)
        if item_id.startswith('db_timeout'):
            raise ItemProcessingError(f"Database timeout for record {item_id}", item_id=item_id)
        
        # Simulate successful database operation
        # In real implementation: cursor.execute(sql, parameters)
        pass


def main():
    """Demonstrate database batch processing."""
    # Sample data that might come from a CSV file or API
    customer_records = [
        {"id": 1, "name": "Tech Corp", "email": "admin@tech-corp.com", "industry": "Technology"},
        {"id": 2, "name": "Health Systems", "email": "info@healthsys.com", "industry": "Healthcare"},
        {"id": "db_timeout", "name": "Timeout Co", "email": "contact@timeout.com", "industry": "Finance"},
        {"id": 4, "name": "Retail Plus", "email": "support@retail.com", "industry": "Retail"},
        {"id": 5, "name": "Invalid Email", "email": "not-an-email", "industry": "Manufacturing"},
        {"id": "fk_error", "name": "FK Violation Corp", "email": "test@fk.com", "industry": "InvalidIndustry"},
        {"id": 7, "name": "Success Corp", "email": "hello@success.com", "industry": "Technology"}
    ]
    
    print("Database Batch Processor Demo")
    print("=" * 50)
    
    # Initialize with database configuration
    db_processor = DatabaseBatchProcessor(
        connection_string="postgresql://user:pass@localhost:5432/crm_db",
        batch_size=3,
        max_retries=2,
        retry_delay=0.5
    )
    
    try:
        results = db_processor.process_batches(customer_records)
        
        print(f"\nProcessing Results:")
        print(f"  Total Records: {results['total_processed']}")
        print(f"  Successfully Inserted: {results['successful']}")
        print(f"  Failed Insertions: {results['failed']}")
        print(f"  Database Retries: {results['retries_attempted']}")
        print(f"  Success Rate: {results['success_rate']:.1f}%")
        
        if results['failed'] > 0:
            print(f"\n⚠️ {results['failed']} records require manual review")
            print("  Common causes: constraint violations, data format issues")
        
    except Exception as e:
        print(f"Critical database processing error: {e}")


if __name__ == "__main__":
    main()