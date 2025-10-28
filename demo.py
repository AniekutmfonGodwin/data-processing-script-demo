#!/usr/bin/env python3
"""
Demo script showing BatchProcessor usage in a realistic scenario.

This demonstrates how the BatchProcessor would be used in a production environment
for processing customer data with error handling and retry logic.
"""

import logging
from typing import List, Dict, Any

from src.batch_processor import BatchProcessor
from src.exceptions import BatchProcessingError, ValidationError


def generate_sample_customer_data() -> List[Dict[str, Any]]:
    """Generate sample customer data including some problematic records."""
    return [
        {"id": 1, "name": "Acme Corp", "email": "contact@acme.com", "status": "active"},
        {"id": 2, "name": "Beta Industries", "email": "info@beta.com", "status": "active"},
        {"id": "error_temp", "name": "Temp Error Co", "email": "temp@error.com", "status": "pending"},
        {"id": 4, "name": "Delta Systems", "email": "hello@delta.com", "status": "active"},
        {"name": "Missing ID Corp", "email": "missing@id.com", "status": "active"},  # Invalid - no ID
        {"id": 6, "name": "Epsilon Ltd", "email": "contact@epsilon.com", "status": "inactive"},
        {"id": "error_permanent", "name": "Permanent Error Inc", "email": "fail@perm.com", "status": "error"},
        {"id": 8, "name": "Gamma Solutions", "email": "team@gamma.com", "status": "active"},
        {"id": 9, "name": "Healthcare Plus", "email": "info@health.com", "status": "active"},
        {"id": 10, "name": "Innovate Tech", "email": "hello@innovate.com", "status": "pending"},
        {"id": 11, "name": "Jupiter Enterprises", "email": "contact@jupiter.com", "status": "active"},
        {"id": 12, "name": "Kappa Logistics", "email": "logistics@kappa.com", "status": "active"}
    ]


def main():
    """Demonstrate batch processing with realistic customer data."""
    # Configure logging to see processing details
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 60)
    print("BatchProcessor Demo - Customer Data Processing")
    print("=" * 60)
    
    # Generate sample data
    customer_data = generate_sample_customer_data()
    print(f"\nGenerated {len(customer_data)} customer records for processing")
    
    # Initialize processor with smaller batch size for demo
    processor = BatchProcessor(batch_size=4, max_retries=2, retry_delay=0.5)
    
    try:
        print("\nStarting batch processing...")
        results = processor.process_batches(customer_data)
        
        print("\n" + "=" * 60)
        print("PROCESSING RESULTS")
        print("=" * 60)
        print(f"Total items processed: {results['total_processed']}")
        print(f"Successfully processed: {results['successful']}")
        print(f"Failed items: {results['failed']}")
        print(f"Retry attempts made: {results['retries_attempted']}")
        print(f"Success rate: {results['success_rate']:.1f}%")
        
        # Show processing efficiency
        if results['total_processed'] > 0:
            efficiency = (results['successful'] / results['total_processed']) * 100
            print(f"Processing efficiency: {efficiency:.1f}%")
        
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        
        if results['failed'] == 0:
            print("✅ All items processed successfully!")
        else:
            print(f"⚠️  {results['failed']} items failed after all retry attempts")
            print("   These would typically be logged for manual review")
        
        if results['retries_attempted'] > 0:
            print(f"🔄 Retry mechanism handled {results['retries_attempted']} transient failures")
        
    except (BatchProcessingError, ValidationError) as e:
        print(f"\n❌ Processing failed: {e}")
        return 1
    
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 1
    
    print("\n✨ Demo completed successfully!")
    return 0


if __name__ == "__main__":
    exit(main())