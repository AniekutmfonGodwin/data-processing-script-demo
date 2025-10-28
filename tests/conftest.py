"""Test configuration and shared fixtures for the batch processor test suite."""

import pytest
from typing import List, Dict, Any


@pytest.fixture
def sample_data() -> List[Dict[str, Any]]:
    """Provide sample data for testing batch processing operations."""
    return [
        {"id": 1, "name": "Alice Johnson", "email": "alice@company.com", "status": "active"},
        {"id": 2, "name": "Bob Smith", "email": "bob@company.com", "status": "active"},
        {"id": 3, "name": "Charlie Brown", "email": "charlie@company.com", "status": "inactive"},
        {"id": 4, "name": "Diana Prince", "email": "diana@company.com", "status": "active"},
        {"id": 5, "name": "Edward Norton", "email": "edward@company.com", "status": "pending"}
    ]


@pytest.fixture
def error_prone_data() -> List[Dict[str, Any]]:
    """Provide data with items that will trigger processing errors."""
    return [
        {"id": 1, "name": "Valid Item", "email": "valid@company.com"},
        {"id": "error_item", "name": "This will fail", "email": "error@company.com"},
        {"id": 3, "name": "Another Valid", "email": "valid2@company.com"},
        {"id": "error_permanent", "name": "Permanent failure", "email": "fail@company.com"}
    ]


@pytest.fixture
def invalid_data() -> List[Dict[str, Any]]:
    """Provide data with validation issues."""
    return [
        {"name": "Missing ID", "email": "missing@company.com"},  # No ID field
        {"id": 2, "email": "missing_name@company.com"},  # Missing name
        {"id": 3, "name": "Valid Item", "email": "valid@company.com"}  # Valid item
    ]


@pytest.fixture
def large_dataset() -> List[Dict[str, Any]]:
    """Generate a larger dataset for batch processing tests."""
    return [
        {"id": i, "name": f"User_{i}", "email": f"user{i}@company.com", "batch": i // 10}
        for i in range(1, 25)  # 24 items to test multiple batches
    ]