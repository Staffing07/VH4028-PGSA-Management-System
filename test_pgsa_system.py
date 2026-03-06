# test_pgsa_system.py
import pytest
import tempfile
import os
import sys
from datetime import datetime, timedelta

# Import functions from your main application
from VH4028_Assignment import (
    format_date_uk,
    validate_swd_operations,
    get_next_request_id,
    safe_sort_key,
    format_organization_name,
    get_past_date_input,
    load_records_from_file,
    save_records_to_file,
    find_record_by_id,
    validate_status_transition,
    get_default_gis_contact,
    validate_record_data,
    get_next_pgsa_reference,
    get_updatable_fields_for_status,
    VALID_STATUSES
)

# =============================================================================
# FIXTURES (Test Data Setup)
# =============================================================================

@pytest.fixture
def sample_record():
    """Standard test record"""
    return {
        'request_id': 1,
        'org_name': 'Test Organization Ltd',
        'org_contact_name': 'John Doe',
        'org_contact_email': 'john@test.com',
        'request_received_date': '2026-01-15',
        'contract_value': '25000.0',
        'data_required_details': 'Property data',
        'data_delivery_format': 'Shapefile',
        'status': 'Pre-Agreement',
        'pgsa_ref': '',
        'swd_file_name': '',
        'swd_issue_date': '',
        'mapping_data_issued': False,
        'mdc_department_contact_name': 'Steve Owen',
        'mdc_department_contact_email': 'sowen@mansfield.gov.uk',
        'mdc_gis_contact_name': 'Steven Noel',
        'mdc_gis_contact_email': 'snoel@mansfield.gov.uk',
        'notes': 'Test record',
        'last_updated_date': '2026-03-04 10:30:00'
    }

@pytest.fixture
def sample_records(sample_record):
    """Collection of test records with different statuses"""
    return [
        sample_record,
        {**sample_record, 'request_id': 2, 'org_name': 'Another Company', 'status': 'In Progress', 'pgsa_ref': 'MDC001234'},
        {**sample_record, 'request_id': 3, 'org_name': 'Third Organization', 'status': 'Live', 'pgsa_ref': 'MDC001235'},
        {**sample_record, 'request_id': 4, 'org_name': 'Ended Company', 'status': 'Ended', 'pgsa_ref': 'MDC001236'}
    ]

@pytest.fixture
def temp_json_file():
    """Temporary JSON file for testing file operations"""
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.json')
    temp_file.close()
    yield temp_file.name
    if os.path.exists(temp_file.name):
        os.unlink(temp_file.name)

# =============================================================================
# UTILITY FUNCTION TESTS
# =============================================================================

class TestUtilityFunctions:
    
    @pytest.mark.parametrize("input_date,expected", [
        ("2026-03-04", "04/03/2026"),
        ("2025-12-25", "25/12/2025"),
        ("2026-01-01", "01/01/2026"),
        ("", ""),
        (None, ""),
        ("2026-03-04 14:30:25", "04/03/2026"),  # Should handle datetime strings
    ])
    def test_format_date_uk(self, input_date, expected):
        """Test UK date formatting"""
        assert format_date_uk(input_date) == expected
    
    def test_format_date_uk_invalid(self):
        """Test date formatting with invalid input"""
        result = format_date_uk("invalid-date")
        assert result == "invalid-date"  # Should return original string
    
    @pytest.mark.parametrize("input_name,expected", [
        ("test company ltd", "Test Company Ltd"),
        ("UPPERCASE ORG", "Uppercase Org"),
        ("lowercase org", "Lowercase Org"),
        ("  extra spaces  ", "Extra Spaces"),
        ("", ""),
        ("single", "Single")
    ])
    def test_format_organization_name(self, input_name, expected):
        """Test organization name formatting"""
        assert format_organization_name(input_name) == expected
    
    @pytest.mark.parametrize("status,operation,expected", [
        ("In Progress", "File Name Update", True),
        ("In Progress", "Issue Date Update", True),
        ("Pre-Agreement", "File Name Update", False),
        ("Live", "Issue Date Update", False),
        ("Ended", "File Name Update", False)
    ])
    def test_validate_swd_operations(self, status, operation, expected):
        """Test SWD operation validation"""
        assert validate_swd_operations(status, operation) == expected

    def test_get_next_request_id_with_records(self, sample_records):
        """Test getting next request ID with existing records"""
        next_id = get_next_request_id(sample_records)
        max_id = max(record['request_id'] for record in sample_records)
        assert next_id == max_id + 1

    def test_get_next_request_id_empty(self):
        """Test getting next request ID with no records"""
        assert get_next_request_id([]) == 1

    def test_safe_sort_key_valid_datetime(self):
        """Test safe sort key with valid datetime"""
        record = {'last_updated_date': '2026-03-04 14:30:25'}
        result = safe_sort_key(record)
        expected = datetime.strptime('2026-03-04 14:30:25', '%Y-%m-%d %H:%M:%S')
        assert result == expected

    def test_safe_sort_key_empty(self):
        """Test safe sort key with empty/missing date"""
        record = {'last_updated_date': ''}
        result = safe_sort_key(record)
        assert result == datetime.min

    def test_safe_sort_key_invalid(self):
        """Test safe sort key with invalid date"""
        record = {'last_updated_date': 'invalid-date'}
        result = safe_sort_key(record)
        assert result == datetime.min

# =============================================================================
# BUSINESS LOGIC TESTS
# =============================================================================

class TestBusinessLogic:
    
    @pytest.mark.parametrize("current,new,expected", [
        ("Pre-Agreement", "In Progress", True),
        ("Pre-Agreement", "Refused", True),
        ("Pre-Agreement", "Cancelled", True),
        ("In Progress", "Live", True),
        ("In Progress", "Cancelled", True),
        ("Live", "Ended", True),
        ("Live", "Cancelled", True),
        ("Pre-Agreement", "Live", False),
        ("In Progress", "Pre-Agreement", False),
        ("Live", "In Progress", False),
        ("Ended", "Live", False),
        ("Ended", "In Progress", False),
        ("Cancelled", "Live", False)
    ])
    def test_validate_status_transition(self, current, new, expected):
        """Test status transition validation"""
        assert validate_status_transition(current, new) == expected

    @pytest.mark.parametrize("status,expected", [
        ("Pre-Agreement", "Steven Noel"),
        ("Refused", "Steven Noel"),
        ("Cancelled", "Steven Noel"),
        ("In Progress", ""),
        ("Live", "")
    ])
    def test_get_default_gis_contact(self, status, expected):
        """Test default GIS contact assignment"""
        assert get_default_gis_contact(status) == expected

    def test_validate_record_data_valid(self, sample_record):
        """Test record validation with valid data"""
        errors = validate_record_data(sample_record)
        assert len(errors) == 0

    def test_validate_record_data_missing_org_name(self, sample_record):
        """Test record validation with missing organization name"""
        sample_record['org_name'] = ''
        errors = validate_record_data(sample_record)
        assert len(errors) > 0
        assert any('organization name' in error.lower() for error in errors)

    def test_validate_record_data_invalid_status(self, sample_record):
        """Test record validation with invalid status"""
        sample_record['status'] = 'Invalid Status'
        errors = validate_record_data(sample_record)
        assert len(errors) > 0
        assert any('invalid status' in error.lower() for error in errors)

    def test_validate_record_data_business_rules(self, sample_record):
        """Test record validation business rules"""
        # In Progress status requires PGSA reference
        sample_record['status'] = 'In Progress'
        sample_record['pgsa_ref'] = ''
        errors = validate_record_data(sample_record)
        assert any('pgsa reference required' in error.lower() for error in errors)

    def test_get_next_pgsa_reference_empty(self):
        """Test PGSA reference generation with no existing records"""
        result = get_next_pgsa_reference([])
        assert result == "MDC000001"

    def test_get_next_pgsa_reference_existing(self, sample_records):
        """Test PGSA reference generation with existing references"""
        # Add some PGSA references to test records
        sample_records[1]['pgsa_ref'] = 'MDC000005'
        sample_records[2]['pgsa_ref'] = 'MDC000010'
        
        result = get_next_pgsa_reference(sample_records)
        assert result == "MDC000011"  # Should be next after highest (10)

    @pytest.mark.parametrize("status,expected_count", [
        ("Pre-Agreement", 7),  # Base fields only
        ("In Progress", 9),    # Base fields + SWD fields
        ("Live", 10),          # Base fields + SWD fields + issue date
        ("Ended", 1),          # Only notes
        ("Cancelled", 1),      # Only notes
        ("Refused", 1)         # Only notes
    ])
    def test_get_updatable_fields_for_status(self, status, expected_count):
        """Test updatable fields based on status"""
        fields = get_updatable_fields_for_status(status)
        assert len(fields) == expected_count

# =============================================================================
# RECORD OPERATIONS TESTS
# =============================================================================

class TestRecordOperations:
    
    def test_find_record_by_id_exists(self, sample_records):
        """Test finding existing record by ID"""
        record = find_record_by_id(sample_records, '1')
        assert record is not None
        assert record['request_id'] == 1
        assert record['org_name'] == 'Test Organization Ltd'

    def test_find_record_by_id_not_exists(self, sample_records):
        """Test finding non-existing record by ID"""
        record = find_record_by_id(sample_records, '999')
        assert record is None

    def test_find_record_by_id_string_conversion(self, sample_records):
        """Test that ID comparison works with string/int conversion"""
        record = find_record_by_id(sample_records, 1)  # Integer input
        assert record is not None
        assert record['request_id'] == 1

# =============================================================================
# FILE OPERATIONS TESTS
# =============================================================================

class TestFileOperations:
    
    def test_save_and_load_records_success(self, sample_records, temp_json_file):
        """Test successful save and load operations"""
        # Save records
        result = save_records_to_file(sample_records, temp_json_file)
        assert result is True
        
        # Verify file exists
        assert os.path.exists(temp_json_file)
        
        # Load records
        loaded_records = load_records_from_file(temp_json_file)
        
        # Verify data integrity
        assert len(loaded_records) == len(sample_records)
        assert loaded_records[0]['org_name'] == sample_records[0]['org_name']
        assert loaded_records[0]['request_id'] == sample_records[0]['request_id']
        assert loaded_records[1]['status'] == sample_records[1]['status']

    def test_load_nonexistent_file(self):
        """Test loading from non-existing file"""
        records = load_records_from_file('definitely_does_not_exist.json')
        assert records == []

    def test_load_empty_file(self, temp_json_file):
        """Test loading from empty file"""
        # Create empty file
        with open(temp_json_file, 'w') as f:
            f.write('')
        
        records = load_records_from_file(temp_json_file)
        assert records == []

    def test_save_records_data_types(self, temp_json_file):
        """Test saving records with various data types"""
        test_records = [
            {
                'request_id': 1,
                'org_name': 'Test Org',
                'contract_value': '25000.50',
                'mapping_data_issued': True,
                'status': 'Live',
                'notes': '',
                'last_updated_date': '2026-03-04 14:30:25'
            }
        ]
        
        # Save and reload
        save_result = save_records_to_file(test_records, temp_json_file)
        assert save_result is True
        
        loaded_records = load_records_from_file(temp_json_file)
        
        # Verify data types are preserved
        record = loaded_records[0]
        assert isinstance(record['request_id'], int)
        assert isinstance(record['org_name'], str)
        assert isinstance(record['mapping_data_issued'], bool)

# =============================================================================
# CONSTANTS TESTS
# =============================================================================

class TestConstants:
    
    def test_valid_statuses_constant(self):
        """Test that VALID_STATUSES contains expected values"""
        expected_statuses = [
            "Pre-Agreement", "In Progress", "Live", 
            "Ended", "Refused", "Cancelled"
        ]
        
        assert VALID_STATUSES == expected_statuses
        assert len(VALID_STATUSES) == 6
        assert "Pre-Agreement" in VALID_STATUSES
        assert "Live" in VALID_STATUSES

# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestIntegration:
    
    def test_record_workflow_pre_to_progress(self, sample_record):
        """Test complete workflow from Pre-Agreement to In Progress"""
        # Start with Pre-Agreement
        assert sample_record['status'] == 'Pre-Agreement'
        assert sample_record['pgsa_ref'] == ''
        
        # Simulate approval to In Progress
        if validate_status_transition(sample_record['status'], 'In Progress'):
            sample_record['status'] = 'In Progress'
            sample_record['pgsa_ref'] = 'MDC000001'
            sample_record['mdc_gis_contact_name'] = 'Ian Green'
            sample_record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Verify state
        assert sample_record['status'] == 'In Progress'
        assert sample_record['pgsa_ref'] == 'MDC000001'
        assert sample_record['mdc_gis_contact_name'] == 'Ian Green'
        
        # Validate new state
        errors = validate_record_data(sample_record)
        assert len(errors) == 0

    def test_record_workflow_progress_to_live(self, sample_record):
        """Test workflow from In Progress to Live"""
        # Set up In Progress state
        sample_record['status'] = 'In Progress'
        sample_record['pgsa_ref'] = 'MDC000001'
        
        # Simulate issuing mapping data
        sample_record['swd_file_name'] = 'test_mapping_2026.swd'
        sample_record['swd_issue_date'] = '2026-03-01'
        sample_record['mapping_data_issued'] = True
        sample_record['status'] = 'Live'
        
        # Verify Live state
        assert sample_record['status'] == 'Live'
        assert sample_record['swd_file_name'] == 'test_mapping_2026.swd'
        assert sample_record['mapping_data_issued'] is True

    def test_end_to_end_file_and_validation(self, sample_records, temp_json_file):
        """Test end-to-end file operations with validation"""
        # Save original records
        save_result = save_records_to_file(sample_records, temp_json_file)
        assert save_result is True
        
        # Load records
        loaded_records = load_records_from_file(temp_json_file)
        assert len(loaded_records) == len(sample_records)
        
        # Validate each loaded record
        for record in loaded_records:
            errors = validate_record_data(record)
            # Some test records might intentionally have validation errors
            # but they should still load successfully
            assert isinstance(errors, list)
        
        # Test finding records
        for original_record in sample_records:
            found_record = find_record_by_id(loaded_records, str(original_record['request_id']))
            assert found_record is not None
            assert found_record['org_name'] == original_record['org_name']

# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v"])