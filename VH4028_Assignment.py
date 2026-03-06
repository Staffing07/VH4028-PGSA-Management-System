import json
from datetime import datetime
import os

# 1. CONSTANTS
# 2. UTILITY FUNCTIONS (format_date_uk, etc.)
# 3. VALIDATION FUNCTIONS (validate_organisation_name, etc.)
# 4. INPUT HELPER FUNCTIONS (get_organisation_name, etc.)
# 5. CRUD OPERATIONS ← PUT update_record_field_simple HERE
# 6. BUSINESS LOGIC (status transitions, etc.)
# 7. MAIN MENU FUNCTIONS

# =============================================================================
# CONSTANTS AND CONFIGURATION
# =============================================================================

VALID_STATUSES = ["Pre-Agreement", "In Progress", "Live", "Ended", "Refused", "Cancelled"]
DATA_FILE = "pgsa_records.json"

# =============================================================================
# UTILITY FUNCTIONS (Small helper functions used throughout)
# =============================================================================

def format_date_uk(date_str):
    """Convert YYYY-MM-DD to DD/MM/YYYY format"""
    if not date_str or date_str == '':
        return ''
    try:
        date_part = str(date_str).split(' ')[0]  # Get date part only
        date_obj = datetime.strptime(date_part, '%Y-%m-%d')
        return date_obj.strftime('%d/%m/%Y')
    except ValueError:
        return date_str

def validate_swd_operations(record_status, operation):
    """Validate if SWD operations are allowed for the current status"""
    if record_status != "In Progress":
        print(f"\n SWD {operation} Not Allowed - Invalid Status")
        print(f"Current status: {record_status}")
        print("SWD file operations are only permitted when status is 'In Progress'.")
        print("\nWorkflow reminder:")
        print("• Pre-Agreement - In Progress - Live - Ended")
        print("• SWD files can only be managed during 'In Progress' status")
        return False
    return True

def get_next_request_id(records):
    """Generate the next available request ID"""
    if not records:
        return 1
    return max(record.get('request_id', 0) for record in records) + 1

def safe_sort_key(record):
    """Create a safe sorting key for last_updated_date"""
    last_updated = record.get('last_updated_date', '')
    if not last_updated or last_updated == '':
        return datetime.min
    
    try:
        date_str = str(last_updated).strip()
        if ' ' in date_str and ':' in date_str:
            return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        elif ' ' in date_str:
            return datetime.strptime(date_str, '%Y-%m-%d %H:%M')
        elif 'T' in date_str:
            return datetime.strptime(date_str.split('T')[0], '%Y-%m-%d')
        else:
            return datetime.strptime(date_str, '%Y-%m-%d')
    except (ValueError, TypeError):
        return datetime.min

def select_data_delivery_formats(current_formats=""):
    """
    Reusable function for selecting data delivery formats
    Returns the selected formats as a comma-separated string
    """
    valid_formats = ["Shapefile", "GeoJSON", "CSV", "Excel"]
    
    # Parse current formats
    if current_formats:
        selected_formats = [f.strip() for f in current_formats.split(',') if f.strip()]
    else:
        selected_formats = []
    
    while True:
        print(f"\nCurrent formats: {', '.join(selected_formats) if selected_formats else 'None'}")
        print("Select Data Delivery Format(s):")
        
        for i, format_name in enumerate(valid_formats, 1):
            if format_name in selected_formats:
                print(f"{i}. UNSELECT {format_name} [SELECTED]")
            else:
                print(f"{i}. {format_name}")
        
        print("5. Done")
        
        format_choice = input("Enter your choice: ").strip()
        
        if format_choice == '5':
            if selected_formats:
                return ", ".join(selected_formats)
            else:
                print("Please select at least one data delivery format before finishing.")
        elif format_choice in ['1', '2', '3', '4']:
            chosen_format = valid_formats[int(format_choice) - 1]
            if chosen_format not in selected_formats:
                selected_formats.append(chosen_format)
                print(f"{chosen_format} has been selected.")
            else:
                selected_formats.remove(chosen_format)
                print(f"{chosen_format} has been unselected.")
        else:
            print("Invalid choice. Please enter a number between 1-5.")
    
def format_organisation_name(name):
    """Format organisation name to proper title case"""
    return name.strip().title()

def get_past_date_input(prompt, allow_today_default=False):
    """Get a date input that cannot be in the future"""
    while True:
        if allow_today_default:
            date_input = input(f"{prompt} or press Enter for today: ").strip()
        else:
            date_input = input(prompt).strip()
        
        # Handle empty input when today is allowed as default
        if not date_input and allow_today_default:
            today_date = datetime.now().strftime('%Y-%m-%d')
            print(f"Using today's date: {datetime.now().strftime('%d/%m/%Y')}")
            return today_date
        
        try:
            date_obj = datetime.strptime(date_input, '%d/%m/%Y')
            
            # Check if date is in the future
            today = datetime.now().date()
            if date_obj.date() > today:
                print(f"Error: Date cannot be in the future. Today is {today.strftime('%d/%m/%Y')}")
                continue
            
            return date_obj.strftime('%Y-%m-%d')
        except ValueError:
            print("Invalid date format. Please use DD/MM/YYYY.")


# =============================================================================
# DATA OPERATIONS (File loading/saving and basic data management)
# =============================================================================

def load_records_from_file(filename=DATA_FILE):
    """Load records from JSON file"""
    try:
        if not os.path.exists(filename):
            print(f"Data file {filename} not found. Starting with sample data.")
            return []
        
        with open(filename, 'r') as file:
            records = json.load(file)
            print(f"Loaded {len(records)} records from {filename}")
            return records
    except Exception as e:
        print(f"Error loading records: {e}")
        return []

def save_records_to_file(records, filename=DATA_FILE):
    """Save records to JSON file"""
    try:
        with open(filename, 'w') as file:
            json.dump(records, file, indent=2)
        print(f"Records saved successfully to {filename}")
        return True
    except Exception as e:
        print(f"Error saving records: {e}")
        return False

def find_record_by_id(records, record_id):
    """Find a record by its ID"""
    for record in records:
        if str(record.get('request_id', '')) == str(record_id):
            return record
    return None

# =============================================================================
# VALIDATION
# =============================================================================

def validate_organisation_name(name):
    """Validate organisation name field"""
    errors = []
    
    if not name or not name.strip():
        errors.append("Organisation name is required")
        return errors, None
    
    name = name.strip()
    
    if len(name) > 50:
        errors.append("Organisation name cannot exceed 50 characters")
    
    return errors, format_organisation_name(name) if not errors else name

def validate_contact_name(name):
    """Validate contact person name"""
    errors = []
    
    if not name or not name.strip():
        errors.append("Contact name is required")
        return errors, None
    
    name = name.strip()
    
    if len(name) > 50:
        errors.append("Contact name cannot exceed 50 characters")
    
    return errors, name.title()

def validate_email(email):
    """Validate email address - simple check"""
    errors = []
    
    if not email or not email.strip():
        errors.append("Email address is required")
        return errors, None
    
    email = email.strip().lower()
    
    if len(email) > 50:
        errors.append("Email address cannot exceed 50 characters")
    
    # Simple email validation - must contain @ and .
    if '@' not in email or '.' not in email:
        errors.append("Invalid email format - must contain @ and .")
    
    return errors, email

def validate_data_details(details):
    """Validate data required details"""
    errors = []
    
    if not details or not details.strip():
        errors.append("Data required details are required")
        return errors, None
    
    details = details.strip()
    
    if len(details) > 250:
        errors.append("Data required details cannot exceed 250 characters")
    
    return errors, details

def validate_mdc_department_contact(name):
    """Validate MDC department contact name"""
    errors = []
    
    if not name or not name.strip():
        errors.append("MDC Department Contact Name is required")
        return errors, None
    
    name = name.strip()
    
    if len(name) > 50:
        errors.append("MDC Department Contact Name cannot exceed 50 characters")
    
    return errors, name.title()

def validate_mdc_email(email):
    """Validate MDC contact email"""
    errors = []
    
    if not email or not email.strip():
        errors.append("MDC contact email is required")
        return errors, None
    
    email = email.strip().lower()
    
    if len(email) > 50:
        errors.append("MDC contact email cannot exceed 50 characters")
    
    # Simple email validation - must contain @ and .
    if '@' not in email or '.' not in email:
        errors.append("Invalid MDC email format - must contain @ and .")
    
    return errors, email

# =============================================================================
# LOGIC/CONDITIONALS
# =============================================================================


def validate_status_transition(from_status, to_status):
    """Validate if status transition is allowed"""
    valid_transitions = {
        "Pre-Agreement": ["In Progress", "Refused", "Cancelled"],
        "In Progress": ["Live", "Cancelled"],
        "Live": ["Ended", "Cancelled"],
        "Ended": [],
        "Refused": [],
        "Cancelled": []
    }
    
    allowed = valid_transitions.get(from_status, [])
    return to_status in allowed

def get_default_gis_contact(status):
    """Get default GIS contact based on status"""
    if status in ["Pre-Agreement", "Refused", "Cancelled"]:
        return "Steven Noel"
    return ""

def validate_record_data(record):
    """Validate a record's data integrity"""
    errors = []
    
    if not record.get('request_id'):
        errors.append("Request ID is required")
    
    if not record.get('org_name', '').strip():
        errors.append("Organisation name is required")
    
    if record.get('status') not in VALID_STATUSES:
        errors.append(f"Invalid status: {record.get('status')}")
    
    # Business rule validations
    status = record.get('status', '')
    pgsa_ref = record.get('pgsa_ref', '')
    
    if status == "In Progress" and not pgsa_ref:
        errors.append("PGSA Reference required for In Progress status")
    
    if status in ["Pre-Agreement", "Refused", "Cancelled"] and pgsa_ref:
        errors.append(f"PGSA Reference should be empty for {status} status")
    
    return errors

def get_status_menu_options(status, admin_mode=False):
    """Get menu options based on record status"""
    if status == "Pre-Agreement":
        return {
            '1': "Approve PGSA",
            '2': "Update Record information",
            '3': "Refuse PGSA Request",
            '4': "Cancel PGSA Request",
            'q': "Return to Main Menu"
        }
    elif status == "In Progress":
        return {
            '1': "Issue Mapping Data",
            '2': "Update Record information",
            '3': "Cancel PGSA Agreement",
            'q': "Return to Main Menu"
        }
    elif status == "Live":
        return {
            '1': "End PGSA Agreement",
            '2': "Update Record information",
            'q': "Return to Main Menu"
        }
    elif status in ["Ended", "Refused", "Cancelled"]:
        print("Record is read-only in this status.")
        return {
            'q': "Return to Main Menu"
        }

def display_status_menu(status, admin_mode=False):
    """Display menu options for a specific status"""
    options = get_status_menu_options(status, admin_mode)
    
    print(f"\n=== {status} Record Options ===")
    for key, description in options.items():
        if key == 'view':
            continue  # Skip non-numbered options
        print(f"{key.upper()}. {description}")
    
    return options

def get_next_pgsa_reference(records):
    """Get the next available PGSA reference number"""
    existing_refs = []
    
    # Collect all existing PGSA reference numbers so we can find the next unused one
    for record in records:
        pgsa_ref = record.get('pgsa_ref', '')
        if pgsa_ref and pgsa_ref.startswith('MDC'):
            # Extract the numeric part
            numeric_part = pgsa_ref[3:]  # Remove 'MDC' prefix
            if numeric_part.isdigit():
                existing_refs.append(int(numeric_part))
    
    # Find the next number not already used
    if not existing_refs:
        next_number = 1
    else:
        next_number = max(existing_refs) + 1
    
    # Format as MDC followed by 6 digits
    return f"MDC{str(next_number).zfill(6)}"

def approve_pgsa_agreement(record, records):
    """Handle Pre-Agreement to In Progress transition"""
    print(f"\n=== Approve PGSA Request ===")
    print(f"Organisation: {record.get('org_name', '')}")
    
    # Get PGSA Reference
    pgsa_ref = input("Enter PGSA Reference (or press Enter to auto-assign): ").strip()
    
    if not pgsa_ref:
        # Auto-assign next available reference
        pgsa_ref = get_next_pgsa_reference(records)
        print(f"Auto-assigned PGSA Reference: {pgsa_ref}")
    else:
        # Validate manual entry format - MDC followed by 6 digits = 9 characters total
        if not (pgsa_ref.startswith('MDC') and len(pgsa_ref) == 9 and pgsa_ref[3:].isdigit()):
            print("Invalid format. PGSA Reference must be in MDC000000 format.")
            return False
        print(f"PGSA Reference set to: {pgsa_ref}")
    
    # Get agreement date
    agreement_date = get_past_date_input("Enter Agreement Date (DD/MM/YYYY)", allow_today_default=True)
    
    # Assign GIS Officer
    gis_officers = {
        '1': ('Ian Green', 'igreen@mansfield.gov.uk'),
        '2': ('Terry White', 'twhite@mansfield.gov.uk'), 
        '3': ('David Stafford', 'dstafford@mansfield.gov.uk')
    }
    
    print("\nAssign GIS Officer:")
    for key, (name, email) in gis_officers.items():
        print(f"{key}. {name}")
    
    while True:
        gis_choice = input("Select GIS Officer (1-3): ").strip()
        if gis_choice in gis_officers:
            gis_name, gis_email = gis_officers[gis_choice]
            break
        print("Invalid choice. Please select 1, 2, or 3.")
    
    # Update record
    record['pgsa_ref'] = pgsa_ref
    record['status'] = 'In Progress'
    record['agreement_date'] = agreement_date
    record['mdc_gis_contact_name'] = gis_name
    record['mdc_gis_contact_email'] = gis_email
    record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"\nPGSA Agreement Approved!")
    print(f"  PGSA Reference: {pgsa_ref}")
    print(f"  Agreement Date: {format_date_uk(agreement_date)}")
    print(f"  Status: In Progress")
    print(f"  GIS Officer: {gis_name}")
    
    return True

def get_updatable_fields_for_status(status):
    """Return list of fields that can be updated for each status"""
    base_fields = [
        ('org_name', 'Organisation Name'),
        ('org_contact_name', 'Organisation Contact Name'),
        ('org_contact_email', 'Organisation Contact Email'),
        ('contract_value', 'Contract Value'),
        ('data_required_details', 'Data Required Details'),
        ('data_delivery_format', 'Data Delivery Format'),
        ('notes', 'Notes')
    ]
    
    if status == "Pre-Agreement":
        # Only allow basic fields for Pre-Agreement
        return base_fields
        
    elif status == "In Progress":
        # Add SWD and progress fields
        return base_fields + [
            ('swd_file_name', 'SWD File Name'),
            ('mdc_department_contact_name', 'MDC Department Contact'),
            ('mdc_department_contact_email', 'MDC Department Email')
        ]
        
    elif status == "Live":
        # Add issued date for Live status
        return base_fields + [
            ('swd_file_name', 'SWD File Name'),
            ('swd_issue_date', 'SWD Issue Date'),
            ('mdc_department_contact_name', 'MDC Department Contact'),
            ('mdc_department_contact_email', 'MDC Department Email')
        ]
    
    # For ended/cancelled/refused - very limited updates
    return [
        ('notes', 'Notes')
    ]

def update_record_for_status(record, status):
    """Update record with status-appropriate fields only"""
    updatable_fields = get_updatable_fields_for_status(status)
    
    if not updatable_fields:
        print("No fields can be updated for this status.")
        return False
    
    while True:
        print(f"\n=== Update {status} Record ===")
        print("What would you like to update?")
        
        for i, (field_key, field_name) in enumerate(updatable_fields, 1):
            print(f"{i}. {field_name}")
        
        print(f"{len(updatable_fields) + 1}. Cancel Update")
        
        choice = input(f"Enter your choice (1-{len(updatable_fields) + 1}): ").strip()
        
        if choice.isdigit():
            choice_num = int(choice)
            if choice_num == len(updatable_fields) + 1:
                print("Update cancelled.")
                return False
            elif 1 <= choice_num <= len(updatable_fields):
                field_key, field_name = updatable_fields[choice_num - 1]
                
                # Use existing update logic for specific fields
                current_value = record.get(field_key, '')
                print(f"Current {field_name}: {current_value}")


                
        if field_key == 'org_name':
            while True:
                new_value = input(f"Enter new Organisation Name: ").strip()
                errors, validated_value = validate_organisation_name(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"Organisation Name updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
    
        elif field_key == 'org_contact_name':
            while True:
                new_value = input(f"Enter new Organisation Contact Name: ").strip()
                errors, validated_value = validate_contact_name(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"Organisation Contact Name updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif field_key == 'org_contact_email':
            while True:
                new_value = input(f"Enter new Organisation Contact Email: ").strip()
                errors, validated_value = validate_email(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"Organisation Contact Email updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif field_key == 'contract_value':
            while True:
                try:
                    new_value = input("Enter new Contract Value (£): ").strip()
                    record[field_key] = str(float(new_value.replace('£', '').replace(',', '')))
                    print(f"Contract Value updated.")
                    break
                except ValueError:
                    print("Error: Invalid contract value. Please enter a number.")
        
        elif field_key == 'data_required_details':
            while True:
                new_value = input(f"Enter new Data Required Details: ").strip()
                errors, validated_value = validate_data_details(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"Data Required Details updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif field_key == 'data_delivery_format':
            # Use the same toggle function as add_new_record
            current_formats = record.get('data_delivery_format', '')
            new_formats = select_data_delivery_formats(current_formats)
            record[field_key] = new_formats
            print(f"Data Delivery Format updated to: {new_formats}")
        
        elif field_key == 'mdc_department_contact_name':
            while True:
                new_value = input(f"Enter new MDC Department Contact Name: ").strip()
                errors, validated_value = validate_mdc_department_contact(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"MDC Department Contact Name updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif field_key == 'mdc_department_contact_email':
            while True:
                new_value = input(f"Enter new MDC Department Contact Email: ").strip()
                errors, validated_value = validate_mdc_email(new_value)
                if not errors:
                    record[field_key] = validated_value
                    print(f"MDC Department Contact Email updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif field_key == 'notes':
            # Notes are optional so no validation needed
            new_value = input("Enter new Notes (optional): ").strip()
            record[field_key] = new_value
            print(f"Notes updated.")
        
        elif field_key == 'swd_file_name':
            new_value = input("Enter new SWD File Name: ").strip()
            record[field_key] = new_value
            print(f"SWD File Name updated.")
        
        elif field_key == 'swd_issue_date':
            while True:
                new_date = input("Enter SWD Issue Date (DD/MM/YYYY) or leave blank to clear: ").strip()
                if not new_date:
                    record[field_key] = ''
                    record['mapping_data_issued'] = False
                    print("SWD Issue Date cleared.")
                    break
                try:
                    date_obj = datetime.strptime(new_date, '%d/%m/%Y')
                    record[field_key] = date_obj.strftime('%Y-%m-%d')
                    record['mapping_data_issued'] = True
                    print(f"SWD Issue Date updated to {new_date}")
                    break
                except ValueError:
                    print("Error: Invalid date format. Please use DD/MM/YYYY.")
        
            # Update last modified timestamp
            record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            return True
                    
        else:
            print("Invalid choice. Please enter a number.")

def issue_mapping_data(record):
    """Handle issuing mapping data for In Progress records"""
    print("\n=== Issue Mapping Data ===")
    
    # Get SWD file name
    current_filename = record.get('swd_file_name', '')
    if current_filename:
        print(f"Current SWD File Name: {current_filename}")
    
    new_filename = input("Enter SWD File Name: ").strip()
    if not new_filename:
        print("SWD File Name is required.")
        return False
    
    # Get issue date using the helper function with today default
    issue_date = get_past_date_input("Enter Issue Date (DD/MM/YYYY)", allow_today_default=True)
    
    # Update record
    record['swd_file_name'] = new_filename
    record['swd_issue_date'] = issue_date
    record['mapping_data_issued'] = True
    record['status'] = 'Live'
    record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"\nMapping Data Issued Successfully!")
    print(f"  SWD File: {new_filename}")
    print(f"  Issue Date: {format_date_uk(issue_date)}")
    print(f"  Status: Live")
    
    return True



# =============================================================================
# DISPLAY FUNCTIONS (All user interface display logic)
# =============================================================================

def display_records_table(records):
    """Display records in a formatted table"""
    if not records:
        print("No records found.")
        return
    
    # Sort records by last updated date (newest first)
    sorted_records = sorted(records, key=safe_sort_key, reverse=True)
    
    # Table headers and column widths
    headers = [
        ("ID", "request_id", 3),
        ("Organisation", "org_name", 30),
        ("Status", "status", 15),
        ("Received", "request_received_date", 12),
        ("PGSA Ref", "pgsa_ref", 12),
        ("Data Issued", "swd_issue_date", 12),
        ("SWD File", "swd_file_name", 30),
        ("GIS Contact", "mdc_gis_contact_name", 16),
        ("Updated", "last_updated_date", 12)
    ]
    
    # Display header
    print("=" * 150)
    print(f"PGSA RECORDS ({len(records)} records)")
    print("=" * 150)
    
    # Print column headers
    header_row = ""
    for header_name, field_key, width in headers:
        header_row += f"{header_name:<{width}} "
    print(header_row)
    print("=" * 150)
    
    # Display records
    for record in sorted_records:
        row = ""
        for header_name, field_key, width in headers:
            value = record.get(field_key, '')
            
            # Format specific fields
            if field_key in ['request_received_date', 'last_updated_date', 'swd_issue_date']:
                if value:
                    value = format_date_uk(str(value))
                else:
                    value = ''
            
            # Truncate long values
            value_str = str(value)
            if len(value_str) > width:
                if width <= 3:
                    value_str = value_str[:width]
                else:
                    value_str = value_str[:width-3] + "..."
            
            row += f"{value_str:<{width}} "
        
        print(row)
    
    print("=" * 150)

def display_single_record(record):
    """Display a single record with all details"""
    fields_to_show = [
        ("Request ID", "request_id"),
        ("Organisation Name", "org_name"),
        ("Status", "status"),
        ("Request Received Date", "request_received_date"),
        ("PGSA Reference", "pgsa_ref"),
        ("Organisation Contact Name", "org_contact_name"),
        ("Organisation Contact Email", "org_contact_email"),
        ("Contract Value", "contract_value"),
        ("Data Required Details", "data_required_details"),
        ("Data Delivery Format", "data_delivery_format"),
        ("SWD File Name", "swd_file_name"),
        ("SWD Issue Date", "swd_issue_date"),
        ("Mapping Data Issued", "mapping_data_issued"),
        ("MDC Department Contact Name", "mdc_department_contact_name"),
        ("MDC Department Contact Email", "mdc_department_contact_email"),
        ("MDC GIS Contact Name", "mdc_gis_contact_name"),
        ("MDC GIS Contact Email", "mdc_gis_contact_email"),
        ("Notes", "notes"),
        ("Last Updated Date", "last_updated_date")
    ]
    
    date_fields = ['request_received_date', 'last_updated_date', 'swd_issue_date']
    
    print(f"\n=== Record Details for ID: {record.get('request_id')} ===")
    
    for field_name, field_key in fields_to_show:
        value = record.get(field_key, 'N/A')
        
        # Format dates
        if field_key in date_fields and value != 'N/A' and value != '':
            value = format_date_uk(str(value))
        elif field_key == 'contract_value' and value != 'N/A' and value != '':
            try:
                value = f"£{float(value):,.2f}"
            except (ValueError, TypeError):
                value = f"£{value}"
        elif field_key == 'mapping_data_issued':
            value = "Yes" if value else "No"
        
        print(f"{field_name}: {value}")
    
    print("=" * 50)

# =============================================================================
# SEARCH FUNCTIONS (All search and filtering operations)
# =============================================================================

def search_records_by_organisation(records):
    """Search records by Organisation name"""
    search_term = input("Enter Organisation name to search for: ").strip()
    if not search_term:
        return []
    
    results = []
    for record in records:
        org_name = record.get('org_name', '').lower()
        if search_term.lower() in org_name:
            results.append(record)
    
    return results

def search_records_by_status(records):
    """Search records by status"""
    print("Available statuses:")
    for i, status in enumerate(VALID_STATUSES, 1):
        print(f"{i}. {status}")
    
    while True:
        choice = input("Select status number or enter status name: ").strip()
        
        if choice.isdigit():
            choice_num = int(choice)
            if 1 <= choice_num <= len(VALID_STATUSES):
                selected_status = VALID_STATUSES[choice_num - 1]
                break
        else:
            if choice in VALID_STATUSES:
                selected_status = choice
                break
        
        print("Invalid choice. Please try again.")
    
    return [record for record in records if record.get('status') == selected_status]

def search_records_by_pgsa_ref(records):
    """Search records by PGSA reference"""
    pgsa_ref = input("Enter PGSA Reference to search for: ").strip()
    if not pgsa_ref:
        return []
    
    return [record for record in records if record.get('pgsa_ref', '').lower() == pgsa_ref.lower()]

def search_records_by_date_range(records):
    """Search records by date range"""
    while True:
        start_date = input("Enter start date (DD/MM/YYYY): ").strip()
        try:
            start_dt = datetime.strptime(start_date, '%d/%m/%Y')
            break
        except ValueError:
            print("Invalid date format. Please use DD/MM/YYYY.")
    
    while True:
        end_date = input("Enter end date (DD/MM/YYYY): ").strip()
        try:
            end_dt = datetime.strptime(end_date, '%d/%m/%Y')
            break
        except ValueError:
            print("Invalid date format. Please use DD/MM/YYYY.")
    
    results = []
    for record in records:
        received_date = record.get('request_received_date', '')
        if received_date:
            try:
                record_dt = datetime.strptime(received_date, '%Y-%m-%d')
                if start_dt <= record_dt <= end_dt:
                    results.append(record)
            except ValueError:
                continue
    
    return results

# =============================================================================
# CRUD OPERATIONS (Create, Read, Update, Delete functions)
# =============================================================================

# Create

def add_new_record(records):
    """Add a new PGSA record with simple validation"""
    print("\n=== Add New PGSA Request ===")
    
    new_record = {}  
    
    # organisation name with validation loop
    while True:
        org_name = input("Enter organisation Name: ").strip()
        errors, validated_name = validate_organisation_name(org_name)
        if not errors:
            new_record['org_name'] = validated_name
            break
        else:
            print(f"Error: {errors[0]}")
    
    # Contact name with validation loop
    while True:
        contact_name = input("Enter organisation Contact Name: ").strip()
        errors, validated_name = validate_contact_name(contact_name)
        if not errors:
            new_record['org_contact_name'] = validated_name
            break
        else:
            print(f"Error: {errors[0]}")
    
    # Contact email with validation loop
    while True:
        contact_email = input("Enter organisation Contact Email: ").strip()
        errors, validated_email = validate_email(contact_email)
        if not errors:
            new_record['org_contact_email'] = validated_email
            break
        else:
            print(f"Error: {errors[0]}")
    
    # Request received date (keep existing function)
    new_record['request_received_date'] = get_past_date_input("Enter Request Received Date (DD/MM/YYYY): ")
    
    # Contract value (keep existing logic)
    while True:
        try:
            contract_value = input("Enter Contract Value (£): ").strip()
            new_record['contract_value'] = str(float(contract_value.replace('£', '').replace(',', '')))
            break
        except ValueError:
            print("Error: Invalid contract value. Please enter a number.")
    
    # Data details with validation loop
    while True:
        data_details = input("Enter Data Required Details: ").strip()
        errors, validated_details = validate_data_details(data_details)
        if not errors:
            new_record['data_required_details'] = validated_details
            break
        else:
            print(f"Error: {errors[0]}")
    
    # Data delivery format selection (keep existing)
    print("\nData Delivery Format selection:")
    new_record['data_delivery_format'] = select_data_delivery_formats()
    
    # MDC Department Contact with validation loop
    while True:
        mdc_contact = input("Enter MDC Department Contact Name: ").strip()
        errors, validated_contact = validate_mdc_department_contact(mdc_contact)
        if not errors:
            new_record['mdc_department_contact_name'] = validated_contact
            break
        else:
            print(f"Error: {errors[0]}")
    
    # MDC Email with validation loop
    while True:
        mdc_email = input("Enter MDC Contact Email: ").strip()
        errors, validated_email = validate_mdc_email(mdc_email)
        if not errors:
            new_record['mdc_department_contact_email'] = validated_email
            break
        else:
            print(f"Error: {errors[0]}")
    
    # Optional notes
    new_record['notes'] = input("Enter Notes (optional): ").strip()
    
    # Set system defaults
    new_record['status'] = 'Pre-Agreement'
    new_record['pgsa_ref'] = ''
    new_record['mdc_gis_contact_name'] = get_default_gis_contact('Pre-Agreement')
    new_record['mdc_gis_contact_email'] = "snoel@mansfield.gov.uk"
    new_record['request_id'] = get_next_request_id(records)
    new_record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    new_record['swd_file_name'] = ''
    new_record['swd_issue_date'] = ''
    new_record['mapping_data_issued'] = False
    
    print("All fields completed successfully!")
    
    # Add to records
    records.append(new_record)
    print(f"\nRecord {new_record['request_id']} added successfully!")
    return True

# Update record

def update_record(records, record_id=None):
    """Update an existing record"""
    if record_id is None:
        record_id = input("Enter Record ID to update: ").strip()
    
    record = find_record_by_id(records, record_id)
    if not record:
        print(f"Record with ID {record_id} not found.")
        return False
    
    while True:
        print(f"\n=== Update Record {record_id} ===")
        print("What would you like to update?")
        print("1. Organisation Name")
        print("2. Status")
        print("3. PGSA Reference")
        print("4. Organisation Contact Name")
        print("5. Organisation Contact Email")
        print("6. Contract Value")
        print("7. Data Required Details")
        print("8. Data Delivery Format")
        print("9. SWD File Name")
        print("10. MDC Department Contact")
        print("11. GIS MDC Officer Assignment")
        print("12. Notes")
        print("13. SWD Issue Date")
        print("14. Cancel update")
        
        choice = input("\nEnter your choice: ").strip()
        
        if choice == '1':
            # organisation Name
            while True:
                new_name = input("Enter new organisation Name: ").strip()
                errors, validated_name = validate_organisation_name(new_name)
                if not errors:
                    record['org_name'] = validated_name
                    print("Organisation Name updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")

        elif choice == '4':
            # Contact Name
            while True:
                new_name = input("Enter new organisation Contact Name: ").strip()
                errors, validated_name = validate_contact_name(new_name)
                if not errors:
                    record['org_contact_name'] = validated_name 
                    print("Organisation Contact Name updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")

        elif choice == '5':
            # Contact Email
            while True:
                new_email = input("Enter new organisation Contact Email: ").strip()
                errors, validated_email = validate_email(new_email)
                if not errors:
                    record['org_contact_email'] = validated_email
                    print("Organisation Contact Email updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif choice == '6':
            # Contract Value
            while True:
                try:
                    new_value = input("Enter new Contract Value (£): ").strip()
                    if new_value:
                        record['contract_value'] = str(float(new_value.replace('£', '').replace(',', '')))
                        print("Contract Value updated.")
                    break
                except ValueError:
                    print("Error: Invalid contract value. Please enter a number.")
        
        elif choice == '7':
            # Data Required Details
            while True:
                new_details = input("Enter new Data Required Details: ").strip()
                errors, validated_details = validate_data_details(new_details)
                if not errors:
                    record['data_required_details'] = validated_details
                    print("Data Required Details updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif choice == '8':
            # Update Data Delivery Format
            current_formats = record.get('data_delivery_format', '')
            new_formats = select_data_delivery_formats(current_formats)
            record['data_delivery_format'] = new_formats
            print("Data Delivery Format updated.")
        
        elif choice == '9':
            # SWD File Name - with validation
            if not validate_swd_operations(record.get('status', ''), "File Name Update"):
                input("Press Enter to continue...")
                continue
            
            current_filename = record.get('swd_file_name', '')
            print(f"Current SWD File Name: {current_filename}")
            new_filename = input("Enter new SWD File Name: ").strip()
            record['swd_file_name'] = new_filename
            print("SWD File Name updated.")
        
        elif choice == '10':
            # MDC Department Contact
            while True:
                new_contact = input("Enter new MDC Department Contact Name: ").strip()
                errors, validated_contact = validate_mdc_department_contact(new_contact)
                if not errors:
                    record['mdc_department_contact_name'] = validated_contact
                    print("MDC Department Contact updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
            
            # Also update email
            while True:
                new_email = input("Enter new MDC Department Contact Email: ").strip()
                errors, validated_email = validate_mdc_email(new_email)
                if not errors:
                    record['mdc_department_contact_email'] = validated_email
                    print("MDC Department Email updated.")
                    break
                else:
                    print(f"Error: {errors[0]}")
        
        elif choice == '12':
            # Notes
            new_notes = input("Enter new Notes: ").strip()
            record['notes'] = new_notes
            print("Notes updated.")
        
        elif choice == '13':
            # SWD Issue Date - with validation
            if not validate_swd_operations(record.get('status', ''), "Issue Date Update"):
                input("Press Enter to continue...")
                continue
            
            while True:
                new_date = input("Enter SWD Issue Date (DD/MM/YYYY) or leave blank to clear: ").strip()
                if not new_date:
                    record['swd_issue_date'] = ''
                    record['mapping_data_issued'] = False
                    print("SWD Issue Date cleared.")
                    break
                try:
                    date_obj = datetime.strptime(new_date, '%d/%m/%Y')
                    record['swd_issue_date'] = date_obj.strftime('%Y-%m-%d')
                    record['mapping_data_issued'] = True
                    
                    # Suggest status update
                    if record.get('status') == "In Progress":
                        update_status = input("SWD issued. Update status to 'Live'? (y/n): ").strip().lower()
                        if update_status == 'y':
                            record['status'] = 'Live'
                            print("Status updated to 'Live'.")
                    
                    print(f"SWD Issue Date updated to {new_date}")
                    break
                except ValueError:
                    print("Invalid date format. Please use DD/MM/YYYY.")
        
        elif choice == '14':
            print("Update cancelled.")
            break
        
        else:
            print("Invalid choice. Please enter a number between 1-14.")
            continue
        
        # Update last modified time
        record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Ask if user wants to make another update
        another = input("Make another update? (y/n): ").strip().lower()
        if another != 'y':
            break
    
    return True

def cancel_record(records, record_id=None):
    """Cancel a PGSA record by changing status to Cancelled"""
    if record_id is None:
        record_id = input("Enter Record ID to cancel: ").strip()
    
    record = find_record_by_id(records, record_id)
    if not record:
        print(f"Record with ID {record_id} not found.")
        return False
    
    current_status = record.get('status', '')
    
    # Check if record can be cancelled
    if current_status in ['Ended', 'Refused']:
        print(f"Cannot cancel record. Current status is '{current_status}'.")
        return False
    
    if current_status == 'Cancelled':
        print("Record is already cancelled.")
        return False
    
    # Show record details for confirmation
    print(f"\n=== Cancel Record {record_id} ===")
    print(f"Organisation: {record.get('org_name', '')}")
    print(f"Current Status: {current_status}")
    print(f"Contract Value: £{float(record.get('contract_value', 0)):,.2f}")
    
    # Confirm cancellation
    confirm = input("\nAre you sure you want to cancel this record? (y/n): ").strip().lower()
    
    if confirm == 'y':
        # Get cancellation reason
        reason = input("Enter cancellation reason: ").strip()
        
        # Update record
        record['status'] = 'Cancelled'
        record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Add cancellation note
        current_notes = record.get('notes', '')
        cancellation_note = f"CANCELLED: {reason} (Date: {datetime.now().strftime('%d/%m/%Y')})"
        
        if current_notes:
            record['notes'] = f"{current_notes}\n{cancellation_note}"
        else:
            record['notes'] = cancellation_note
        
        # Clear PGSA reference if it exists (business rule)
        if current_status == "In Progress":
            record['pgsa_ref'] = ''
            print("PGSA Reference cleared due to cancellation.")
        
        print(f"Record {record_id} has been cancelled successfully.")
        print(f"Reason: {reason}")
        return True
    else:
        print("Cancellation cancelled.")
        return False

def delete_record(records, record_id=None):
    """Delete a record"""
    if record_id is None:
        record_id = input("Enter Record ID to delete: ").strip()
    
    record = find_record_by_id(records, record_id)
    if not record:
        print(f"Record with ID {record_id} not found.")
        return False
    
    # Show record details
    print(f"\nRecord to delete:")
    print(f"ID: {record.get('request_id')}")
    print(f"organisation: {record.get('org_name')}")
    print(f"Status: {record.get('status')}")
    
    confirm = input("\nAre you sure you want to delete this record? (y/n): ").strip().lower()
    if confirm == 'y':
        for i, r in enumerate(records):
            if r.get('request_id') == record.get('request_id'):
                del records[i]
                print(f"Record {record_id} deleted successfully.")
                return True
    else:
        print("Delete cancelled.")
    
    return False

def refuse_pgsa_request(record):
    """Handle refusing a PGSA request (Pre-Agreement to Refused)"""
    print(f"\n=== Refuse PGSA Request ===")
    print(f"Record ID: {record.get('request_id')}")
    print(f"Organization: {record.get('org_name')}")
    
    confirm = input("Are you sure you want to refuse this PGSA request? (y/n): ").strip().lower()
    
    if confirm == 'y':
        # Get refusal reason
        reason = input("Enter refusal reason: ").strip()
        
        # Update record
        record['status'] = 'Refused'
        record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Add refusal note
        current_notes = record.get('notes', '')
        refusal_note = f"REFUSED: {reason} (Date: {datetime.now().strftime('%d/%m/%Y')})"
        
        if current_notes:
            record['notes'] = f"{current_notes}\n{refusal_note}"
        else:
            record['notes'] = refusal_note
        
        print(f"PGSA request refused successfully.")
        print(f"Reason: {reason}")
        return True
    else:
        print("Refusal cancelled.")
        return False

def approve_pgsa_requests_menu(records):
    """Show all Pre-Agreement records and allow approval"""
    # Filter records with Pre-Agreement status
    pre_agreement_records = [record for record in records if record.get('status') == 'Pre-Agreement']
    
    if not pre_agreement_records:
        print("\nNo records with 'Pre-Agreement' status found.")
        input("Press Enter to continue...")
        return
    
    while True:
        print("\n=== Approve PGSA Requests ===")
        print(f"Found {len(pre_agreement_records)} Pre-Agreement records:\n")
        
        # Display Pre-Agreement records in a table
        display_records_table(pre_agreement_records)
        
        print("\nOptions:")
        print("1. Enter Record ID to approve")
        print("2. Return to Admin Menu")
        
        choice = input("Enter your choice (1-2): ").strip()
        
        if choice == '1':
            record_id = input("Enter Record ID to approve: ").strip()
            
            if not record_id.isdigit():
                print("Please enter a valid numeric Record ID.")
                continue
            
            # Find the record in the pre-agreement list
            record_to_approve = None
            for record in pre_agreement_records:
                if str(record.get('request_id')) == record_id:
                    record_to_approve = record
                    break
            
            if record_to_approve:
                # Show the record details
                display_single_record(record_to_approve)
                
                # Confirm approval
                confirm = input(f"\nApprove PGSA for Record ID {record_id}? (y/n): ").strip().lower()
                
                if confirm == 'y':
                    if approve_pgsa_agreement(record_to_approve, records):
                        print(f"\nRecord {record_id} approved successfully!")
                        # Update the local filtered list
                        pre_agreement_records = [record for record in records if record.get('status') == 'Pre-Agreement']
                        
                        # Auto-save after approval
                        save_records_to_file(records)
                    else:
                        print("Approval process was not completed.")
                else:
                    print("Approval cancelled.")
            else:
                print(f"Record ID {record_id} not found in Pre-Agreement records.")
                
            input("Press Enter to continue...")
            
        elif choice == '2':
            break
        else:
            print("Invalid choice. Please enter 1 or 2.")

def end_pgsa_agreement(record):
    """Handle ending a PGSA agreement (Live to Ended)"""
    print(f"\n=== End PGSA Agreement ===")
    print(f"Record ID: {record.get('request_id')}")
    print(f"organisation: {record.get('org_name')}")
    
    confirm = input("Are you sure you want to end this PGSA agreement? (y/n): ").strip().lower()
    
    if confirm == 'y':
        record['status'] = 'Ended'
        record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print("PGSA Agreement ended successfully!")
        print("Status changed to: Ended")
        return True
    else:
        print("Operation cancelled.")
        return False


# =============================================================================
# MENU FUNCTIONS (Navigation and menu systems)
# =============================================================================

def search_menu(records):
    """Search records menu"""
    while True:
        print("\n=== Search Records ===")
        print("1. Search by Organisation Name")
        print("2. Search by Status")
        print("3. Search by PGSA Reference")
        print("4. Search by Date Range")
        print("5. Return to Main Menu")
        
        choice = input("Enter your choice (1-5): ").strip()
        
        results = []
        
        if choice == '1':
            results = search_records_by_organisation(records)
        elif choice == '2':
            results = search_records_by_status(records)
        elif choice == '3':
            results = search_records_by_pgsa_ref(records)
        elif choice == '4':
            results = search_records_by_date_range(records)
        elif choice == '5':
            break
        else:
            print("Invalid choice. Please try again.")
            continue
        
        # Display results and offer next actions
        if results:
            print(f"\nFound {len(results)} record(s):")
            display_records_table(results)
        else:
            print("No records found matching your criteria.")
        
        # Post-search options
        while True:
            print("\nWhat would you like to do next?")
            if results:
                print("1. View a record (enter ID)")
                print("2. Search again")
                print("3. Return to Main Menu")
                next_choice = input("Enter your choice (1-3): ").strip()
                
                if next_choice == '1':
                    # Reuse the existing view_single_record_menu function
                    view_single_record_menu(records)
                    # After viewing records, stay in this post-search menu
                    continue
                elif next_choice == '2':
                    break  # Go back to search menu
                elif next_choice == '3':
                    return  # Exit to main menu
                else:
                    print("Invalid choice. Please enter 1, 2, or 3.")
            else:
                # No results found
                print("1. Search again")
                print("2. Return to Main Menu")
                next_choice = input("Enter your choice (1-2): ").strip()
                
                if next_choice == '1':
                    break  # Go back to search menu
                elif next_choice == '2':
                    return  # Exit to main menu
                else:
                    print("Invalid choice. Please enter 1 or 2.")

def view_single_record_menu(records, admin_mode=False):
    """Menu to select and view a single record"""
    record_id = input("Enter Record ID to view: ").strip()
    
    if not record_id.isdigit():
        print("Please enter a valid numeric Record ID.")
        return False
    
    record = find_record_by_id(records, record_id)
    if not record:
        print(f"Record with ID {record_id} not found.")
        return False
    
    # Display the record and show status menu
    view_record_with_status_menu(records, record_id, admin_mode)
    
    return True

def view_record_with_status_menu(records, record_id, admin_mode=False):
    """View record with status-appropriate menu options"""
    record = find_record_by_id(records, record_id)
    if not record:
        print(f"Record with ID {record_id} not found.")
        return False
    
    status = record.get('status', '')
    
    # Display the record
    display_single_record(record)
    
    if not admin_mode:
        # Non-admin users just view and return
        return True
    
    # Admin mode - show status-appropriate menu
    while True:
        options = display_status_menu(status, admin_mode)
        choice = input("Enter your choice: ").strip().lower()
        
        if choice == 'q':
            return True
            
        # Handle status-specific actions
        if status == "Pre-Agreement":
            if choice == '1':
                # Approve PGSA
                if approve_pgsa_agreement(record, records):
                    status = record.get('status')
                    display_single_record(record)
            elif choice == '2':
                # Update Record
                if update_record_for_status(record, status):
                    display_single_record(record)
            elif choice == '3':
                # Refuse PGSA Request
                if refuse_pgsa_request(record):
                    status = record.get('status')
                    display_single_record(record)
            elif choice == '4':
                # Cancel PGSA Request
                if cancel_record(records, record.get('request_id')):
                    status = record.get('status')
                    display_single_record(record)
        
        elif status == "In Progress":
            if choice == '1':
                # Issue mapping data
                if issue_mapping_data(record):
                    status = record.get('status')
                    display_single_record(record)
            elif choice == '2':
                # Update Record
                if update_record_for_status(record, status):
                    display_single_record(record)
            elif choice == '3':
                # Cancel PGSA Agreement
                if cancel_record(records, record.get('request_id')):
                    status = record.get('status')
                    display_single_record(record)
        
        elif status == "Live":
            if choice == '1':
                # End PGSA Agreement
                if end_pgsa_agreement(record):
                    status = record.get('status')
                    display_single_record(record)
            elif choice == '2':
                # Update Record
                if update_record_for_status(record, status):
                    display_single_record(record)
            # NO OPTION '3' - Cancel is not available for Live records
                
        else:
            print("Invalid choice. Please try again.")
                

def admin_menu(records):
    """Admin mode menu"""
    while True:
        print("\n=== PGSA Management System - ADMIN MODE ===")
        display_records_table(records)
        
        print("\nAdmin Menu:")
        print("1. Approve PGSA Request")
        print("2. View/Update/Cancel/Delete Record")
        print("3. Add New PGSA Request")
        print("4. Search Records")
        print("5. Save Records")
        print("6. Exit Admin Mode")
        print("Q. Exit System")
        
        choice = input("Enter your choice (1-6 or Q): ").strip()
        
        if choice == '1':
            approve_pgsa_requests_menu(records)
        elif choice == '2':
            view_single_record_menu(records, admin_mode=True)
        elif choice == '3':
            if add_new_record(records):
                save_records_to_file(records)
        elif choice == '4':
            search_menu(records)
        elif choice == '5':
            save_records_to_file(records)
        elif choice == '6':
            return False  # Exit admin mode
        elif choice.lower() == 'q':
            return True  # Exit system
        else:
            print("Invalid choice. Please try again.")

def main_menu():
    """Main application menu"""
    records = load_records_from_file()
    
    while True:
        print("\n=== Welcome to the PGSA Management System ===")
        display_records_table(records)
        
        print("\nMenu Options:")
        print("1. View Record")
        print("2. Search Records")
        print("0. Enter Admin Mode")
        print("Q. Exit")
        
        choice = input("Enter your choice (1-2, 0, or Q): ").strip()
        
        if choice == '1':
            view_single_record_menu(records)
        elif choice == '2':
            search_menu(records)
        elif choice == '0':
            # Enter admin mode
            password = input("Enter admin password: ").strip()
            if password == "admin123":  # Simple password check
                print("Access granted. Entering Admin Mode...")
                if admin_menu(records):  # If True, exit system
                    break
                # If False, return to main menu
            else:
                print("Invalid password.")
        elif choice.lower() == 'q':
            break
        else:
            print("Invalid choice. Please try again.")
    
    # Save before exit
    save_records_to_file(records)
    print("Thank you for using the PGSA Management System!")

# =============================================================================
# MAIN APPLICATION ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main_menu()