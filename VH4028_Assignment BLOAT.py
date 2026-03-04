import assignment_hardcoded_data
from datetime import datetime
import json # to store and load records from a file
import os #for saving and loading data to a file

# Update status options throughout the application
VALID_STATUSES = [
    "Pre-Agreement",    # Initial status when request received
    "In Progress",      # After PGSA reference assigned
    "Live",            # After mapping data issued
    "Ended",           # Final status for completed cases
    "Refused",         # Agreement refused
    "Cancelled"        # Agreement cancelled
]

def validate_swd_operations(record_status, operation):
    """Validate if SWD operations are allowed for the current status"""
    if record_status != "In Progress":
        print(f"\n⚠️  SWD {operation} Not Allowed ⚠️")
        print(f"Current status: {record_status}")
        print("SWD file operations are only permitted when status is 'In Progress'.")
        print("\nWorkflow reminder:")
        print("• Pre-Agreement → In Progress → Live → Ended")
        print("• SWD files can only be managed during 'In Progress' status")
        return False
    return True

def save_records_to_file(records, filename="pgsa_records.json"):
    """Save records to a JSON file"""
    try:
        with open(filename, 'w') as file:
            json.dump(records, file, indent=2)
        print(f"Records saved to {filename}")
        return True
    except Exception as e:
        print(f"Error saving records: {e}")
        return False

def load_records_from_file(filename="pgsa_records.json"):
    """Load records from a JSON file, return hardcoded data if file doesn't exist"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r') as file:
                records = json.load(file)
            print(f"Records loaded from {filename}")
            return records
        else:
            print(f"No saved file found. Loading hardcoded data.")
            return assignment_hardcoded_data.create_hardcoded_data()
    except Exception as e:
        print(f"Error loading records: {e}")
        print("Loading hardcoded data instead.")
        return assignment_hardcoded_data.create_hardcoded_data()

def format_date_uk(date_string):
    """Convert date string to UK format for display"""
    if not date_string or date_string == '' or date_string == 'N/A':
        return 'N/A'
    
    try:
        # Handle both date-only and datetime strings
        if 'T' in date_string or ' ' in date_string:
            # DateTime format - extract just the date part for display
            if 'T' in date_string:
                date_part = date_string.split('T')[0]
            else:
                date_part = date_string.split(' ')[0]
            date_obj = datetime.strptime(date_part, '%Y-%m-%d')
        else:
            # Date-only format
            date_obj = datetime.strptime(date_string, '%Y-%m-%d')
        
        return date_obj.strftime('%d/%m/%Y')  # UK format: DD/MM/YYYY
    except ValueError:
        return 'Invalid Date'

def display_menu_records(records, records_per_page=20):
    """Display records in a paginated table format, sorted by last_updated_date (newest first)"""
    if not records:
        print("No records found.")
        return
    
    # Headers without Notes column - Notes only shown in single record view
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
    
    # Sort records by last_updated_date (newest first)
    def safe_sort_key(record):
        """Create a safe sorting key for last_updated_date"""
        last_updated = record.get('last_updated_date', '')
        
        if not last_updated or last_updated == '':
            # Put records with no date at the end
            return datetime.min
        
        try:
            # Handle different datetime formats
            date_str = str(last_updated).strip()
            
            # Format: "2026-01-08 14:30:22" or "2026-01-08"
            if ' ' in date_str and ':' in date_str:
                return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
            elif ' ' in date_str:
                return datetime.strptime(date_str, '%Y-%m-%d %H:%M')
            elif 'T' in date_str:
                # ISO format: "2026-01-08T14:30:22"
                return datetime.strptime(date_str.split('T')[0], '%Y-%m-%d')
            else:
                # Date only: "2026-01-08"
                return datetime.strptime(date_str, '%Y-%m-%d')
                
        except (ValueError, TypeError) as e:
            print(f"DEBUG: Date parsing error for record {record.get('request_id', 'unknown')}: {last_updated} - {e}")
            return datetime.min
    
    # Sort records - newest first (reverse=True)
    try:
        sorted_records = sorted(records, key=safe_sort_key, reverse=True)
    except Exception as e:
        print(f"Sorting error: {e}")
        # Fallback: sort by request_id if date sorting fails
        sorted_records = sorted(records, key=lambda x: x.get('request_id', 0), reverse=True)
    
    # Pagination logic
    total_records = len(sorted_records)
    total_pages = (total_records + records_per_page - 1) // records_per_page if total_records > 0 else 1
    current_page = 1
    
    while True:
        # Calculate page boundaries
        start_index = (current_page - 1) * records_per_page
        end_index = min(start_index + records_per_page, total_records)
        page_records = sorted_records[start_index:end_index]
        
        # Display header - Reduced width since Notes column removed
        print("=" * 150)
        print(f"PGSA RECORDS - Page {current_page} of {total_pages} ({total_records} total records)")
        print("=" * 150)
        
        # Print column headers
        header_row = ""
        for header_name, field_key, width in headers:
            header_row += f"{header_name:<{width}} "
        print(header_row)
        print("=" * 150)
        
        # Display records for current page
        if not page_records:
            print("No records to display on this page.")
        else:
            for record in page_records:
                row = ""
                for header_name, field_key, width in headers:
                    value = record.get(field_key, '')
                    
                    # Format specific fields
                    if field_key in ['request_received_date', 'last_updated_date', 'swd_issue_date']:
                        if value and value != '':
                            value = format_date_uk(str(value))
                        else:
                            value = ''
                    elif field_key == 'contract_value' and value:
                        try:
                            value = f"£{float(value):,.2f}"
                        except (ValueError, TypeError):
                            value = f"£{value}"
                    elif field_key == 'mapping_data_issued':
                        value = "Yes" if value else "No"
                    
                    # Truncate long values to fit columns
                    value_str = str(value)
                    if len(value_str) > width:
                        if width <= 3:
                            value_str = value_str[:width]
                        else:
                            value_str = value_str[:width-3] + "..."
                    
                    row += f"{value_str:<{width}} "
                
                print(row)
        
        print("=" * 150)
        
        # Pagination controls (only show if more than one page)
        if total_pages > 1:
            print(f"\nPage {current_page} of {total_pages}")
            if current_page < total_pages:
                print("N. Next Page")
            if current_page > 1:
                print("P. Previous Page")
            print("R. Return to Menu")
            
            nav_choice = input("Enter choice (N/P/R): ").strip().upper()
            
            if nav_choice == 'N' and current_page < total_pages:
                current_page += 1
                continue
            elif nav_choice == 'P' and current_page > 1:
                current_page -= 1
                continue
            elif nav_choice == 'R':
                break
            else:
                if nav_choice in ['N', 'P']:
                    print("Invalid page navigation.")
                    input("Press Enter to continue...")
                break
        else:
            # Single page - just show return option            
            break


def sort_key(record):
    last_updated = record.get('last_updated_date', '')
    if not last_updated or last_updated == '':
        return datetime.min  # This might be causing issues
    try:
        # Check these datetime parsing lines
        if 'T' in last_updated:
            return datetime.strptime(last_updated, '%Y-%m-%dT%H:%M:%S')
        elif ' ' in last_updated and ':' in last_updated:
            return datetime.strptime(last_updated, '%Y-%m-%d %H:%M:%S')
        else:
            date_obj = datetime.strptime(last_updated, '%Y-%m-%d')
            return date_obj.replace(hour=0, minute=0, second=0)
    except ValueError:
        return datetime.min
    
    sorted_records = sorted(records, key=lambda x: (sort_key(x), x.get('request_id', 0)), reverse=True)
        
    total_records = len(sorted_records)
    total_pages = (total_records + records_per_page - 1) // records_per_page  # Calculate total pages
    current_page = 1
    
    while True:
        start_idx = (current_page - 1) * records_per_page
        end_idx = min(start_idx + records_per_page, total_records)
        page_records = sorted_records[start_idx:end_idx]
        
        # Define headers and their corresponding keys - replaced PGSA dates with PGSA Ref
        headers = [
        ("ID", "request_id", 3),
        ("Organisation", "org_name", 25),           # Increased from 20
        ("Status", "status", 13),                   # Increased for "Pre-Agreement"
        ("Received", "request_received_date", 10),
        ("PGSA Ref", "pgsa_ref", 11),              # Fits MDC2026001
        ("Data Issued", "swd_issue_date", 10),
        ("SWD File", "swd_file_name", 28),         # Increased for filenames
        ("GIS Contact", "mdc_gis_contact_name", 15),
        ("Notes", "notes", 20),                    # For notes column
        ("Updated", "last_updated_date", 10)
        ]

        # Column spacing 
        print("=" * 160)  # Increased separator width
        print(f"PGSA RECORDS - Page {current_page} of {total_pages} ({total_records} total records)")
        print("=" * 160)
        
        # Print header row with 2-space gaps
        header_row = ""
        for header_name, field_key, width in headers:
            header_row += f"{header_name:<{width}} "
        print(header_row)

        print("=" * 160)
        
        # Print records with 2-space gaps and truncation for specified columns
        date_columns = ['request_received_date', 'last_updated_date']  # Removed PGSA date columns
        
        for record in page_records:
            row = ""
        for header_name, field_key, width in headers:
            value = record.get(field_key, '')
            
            # Format specific fields
            if field_key == 'request_received_date' and value:
                value = format_date_uk(str(value))
            elif field_key == 'last_updated_date' and value:
                value = format_date_uk(str(value))
            elif field_key == 'swd_issue_date' and value:
                value = format_date_uk(str(value))
            elif field_key == 'contract_value' and value:
                value = f"£{value}"
            elif field_key == 'notes' and value:
                # Truncate long notes for table display
                value = value[:18] + "..." if len(value) > 20 else value
            elif field_key == 'org_name' and value:
                # Truncate long organisation names
                value = value[:23] + "..." if len(value) > 25 else value
            elif field_key == 'swd_file_name' and value:
                # Truncate long filenames
                value = value[:25] + "..." if len(value) > 28 else value
            
            # Ensure value fits in column width
            value = str(value)[:width]
            row += f"{value:<{width}} "
        
        print(row)
        
        # Pagination controls
        if total_pages > 1:
            print(f"\nPage {current_page} of {total_pages}")
            if current_page < total_pages:
                print("Press 'n' for next page", end="")
            if current_page > 1:
                if current_page < total_pages:
                    print(", 'p' for previous page", end="")
                else:
                    print("Press 'p' for previous page", end="")
            print(", or any other key to continue to menu options")
            
            choice = input().strip().lower()
            if choice == 'n' and current_page < total_pages:
                current_page += 1
                continue
            elif choice == 'p' and current_page > 1:
                current_page -= 1
                continue
            else:
                break
        else:
            break

# Search function to allow searching by organisation name, status, or date range
def search_records(records):
    while True:  # Keep showing search options until user chooses to return
        print("\n=== Search Records ===")
        print("Search by:")
        print("1. Organisation Name")
        print("2. Status")
        print("3. Date Range (Received Date)")
        print("4. PGSA Reference")
        print("5. Return to main menu")
        
        choice = input("Enter your choice (1-5): ").strip()
        
        if choice == '1':
            org_name = input("Enter all or part of the organisation name to search for: ").strip().lower()
            if not org_name:  # Handle empty input
                print("Please enter a valid organisation name.")
                continue
                
            filtered_records = [r for r in records if org_name in r.get('org_name', '').lower()]
            
            if filtered_records:
                print(f"\nFound {len(filtered_records)} records matching '{org_name}':")
                display_menu_records(filtered_records)
                
                # Allow viewing specific record from search results
                while True:
                    print("\nOptions:")
                    print("1. View specific record by ID")
                    print("2. Return to search menu")
                    
                    option = input("Enter your choice (1-2): ").strip()
                    if option == '1':
                        view_single_record(records)
                        break  # Return to search options after viewing record
                    elif option == '2':
                        break  # Return to search options
                    else:
                        print("Invalid choice. Please enter 1 or 2.")
            else:
                print(f"No records found matching '{org_name}'.")
                input("Press Enter to continue...")
                
        elif choice == '2':
            print("\nSelect status to search for:")
            print("1. In Progress")
            print("2. Approved") 
            print("3. Ended")
            print("4. Rejected")
            
            status_choice = input("Enter your choice (1-4): ").strip()
            
            # Map choice to actual status value
            status_map = {
                '1': 'In Progress',
                '2': 'Approved',
                '3': 'Ended',
                '4': 'Rejected'
            }
            
            if status_choice in status_map:
                selected_status = status_map[status_choice]
                filtered_records = [r for r in records if r.get('status', '').lower() == selected_status.lower()]
                
                if filtered_records:
                    print(f"\nFound {len(filtered_records)} records with status '{selected_status}':")
                    display_menu_records(filtered_records)
                    
                    # Allow viewing specific record from search results
                    while True:
                        print("\nOptions:")
                        print("1. View specific record by ID")
                        print("2. Return to search menu")
                        
                        option = input("Enter your choice (1-2): ").strip()
                        if option == '1':
                            view_single_record(records)
                            break  # Return to search options after viewing record
                        elif option == '2':
                            break  # Return to search options
                        else:
                            print("Invalid choice. Please enter 1 or 2.")
                else:
                    print(f"No records found with status '{selected_status}'.")
                    input("Press Enter to continue...")
            else:
                print("Invalid choice. Please enter a number between 1-4.")
                input("Press Enter to continue...")
                
        elif choice == '3':
            # Date range search
            while True:
                start_date = input("Enter start date (DD/MM/YYYY): ").strip()
                if not start_date:
                    print("Please enter a valid start date.")
                    continue
                try:
                    datetime.strptime(start_date, '%d/%m/%Y')
                    break
                except:
                    print("Invalid date format. Please use DD/MM/YYYY")
            
            while True:
                end_date = input("Enter end date (DD/MM/YYYY): ").strip()
                if not end_date:
                    print("Please enter a valid end date.")
                    continue
                try:
                    datetime.strptime(end_date, '%d/%m/%Y')
                    break
                except:
                    print("Invalid date format. Please use DD/MM/YYYY")
            
            # Both dates are valid, proceed with search
            filtered_records = []
            for r in records:
                received_date_str = r.get('request_received_date', '')
                if received_date_str:
                    try:
                        received_date = datetime.strptime(received_date_str, '%Y-%m-%d')
                        start_datetime = datetime.strptime(start_date, '%d/%m/%Y')
                        end_datetime = datetime.strptime(end_date, '%d/%m/%Y')
                        
                        if start_datetime <= received_date <= end_datetime:
                            filtered_records.append(r)
                    except:
                        continue
                        
            if filtered_records:
                print(f"\nFound {len(filtered_records)} records between {start_date} and {end_date}:")
                display_menu_records(filtered_records)
                
                # Allow viewing specific record from search results
                while True:
                    print("\nOptions:")
                    print("1. View specific record by ID")
                    print("2. Return to search menu")
                    
                    option = input("Enter your choice (1-2): ").strip()
                    if option == '1':
                        view_single_record(records)
                        break  # Return to search options after viewing record
                    elif option == '2':
                        break  # Return to search options
                    else:
                        print("Invalid choice. Please enter 1 or 2.")
            else:
                print(f"No records found between {start_date} and {end_date}.")
                input("Press Enter to continue...")
                
        elif choice == '4':
            # New PGSA Reference search with loop - all references start with MDC
            while True:
                print("\n=== PGSA Reference Search ===")
                print("Note: All PGSA references start with 'MDC'")
                pgsa_ref = input("Enter PGSA reference number to search for (or 'q' to return to search menu): ").strip()
                
                if pgsa_ref.lower() == 'q':
                    break  # Exit PGSA reference search, return to main search menu
                
                if not pgsa_ref:
                    print("Please enter a valid PGSA reference or 'q' to return to search menu.")
                    continue
                
                # Convert to uppercase for consistent searching
                pgsa_ref = pgsa_ref.upper()
                
                # Check if reference starts with MDC, if not add it
                if not pgsa_ref.startswith('MDC'):
                    pgsa_ref = 'MDC' + pgsa_ref
                    print(f"Searching for: {pgsa_ref}")
                
                # Validate that it's now 10 characters total (MDC + 7 more)
                if len(pgsa_ref) != 10:
                    print("PGSA reference must be exactly 10 characters total (MDC + 7 alphanumeric characters).")
                    print("Example: MDC2026001")
                    continue
                
                filtered_records = [r for r in records if r.get('pgsa_ref', '').upper() == pgsa_ref]
                
                if filtered_records:
                    print(f"\nFound {len(filtered_records)} record(s) with PGSA reference '{pgsa_ref}':")
                    display_menu_records(filtered_records)
                    
                    # Allow viewing specific record from search results
                    while True:
                        print("\nOptions:")
                        print("1. View specific record by ID")
                        print("2. Search for another PGSA reference")
                        print("3. Return to search menu")
                        
                        option = input("Enter your choice (1-3): ").strip()
                        if option == '1':
                            view_single_record(records)
                            break  # Return to PGSA reference search after viewing
                        elif option == '2':
                            break  # Continue PGSA reference search loop
                        elif option == '3':
                            return  # Return to main search menu
                        else:
                            print("Invalid choice. Please enter 1, 2, or 3.")
                else:
                    print(f"No records found with PGSA reference '{pgsa_ref}'.")
                    print("Please try again with a different reference or 'q' to return to search menu.")
                
        elif choice == '5':
            return  # Return to main menu
            
        else:
            print("Invalid choice. Please enter a number between 1-5.")

def view_single_record(records, admin_mode=False):
    """View a single record in detail"""
    while True:
        record_id = input("Enter the Record ID to view (or 'q' to return to menu): ").strip()
        
        if record_id.lower() == 'q':
            break
        
        if not record_id.isdigit():
            print("Please enter a valid numeric Record ID.")
            continue
        
        # Find the record
        found_record = None
        for record in records:
            if str(record.get('request_id', '')) == record_id:
                found_record = record
                break
        
        if not found_record:
            print(f"Record with ID {record_id} not found.")
            continue
        
        # Define fields to show - THIS WAS THE MISSING DEFINITION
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
        
        # Fields that should be formatted as dates
        date_fields = ['request_received_date', 'last_updated_date', 'swd_issue_date']
        
        # Display the record
        print(f"\n=== Record Details for ID: {record_id} ===")
        
        for field_name, field_key in fields_to_show:  # NOW USING THE CORRECT VARIABLE
            value = found_record.get(field_key, 'N/A')
            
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
        
        # Admin options
        if admin_mode:
            print("\nAdmin Options:")
            print("1. Update this record")
            print("2. Delete this record")
            print("3. View another record")
            print("4. Return to menu")
            
            admin_choice = input("Enter your choice (1-4): ").strip()
            
            if admin_choice == '1':
                update_record(records, record_id)
                # Reload records after update
                records = load_records_from_file()
            elif admin_choice == '2':
                delete_record(records, record_id)
                # Reload records after deletion
                records = load_records_from_file()
                break  # Exit after deletion
            elif admin_choice == '3':
                continue  # Continue the loop to view another record
            elif admin_choice == '4':
                break  # Return to main menu
            else:
                print("Invalid choice.")
                input("Press Enter to continue...")
        else:
            # Non-admin user
            view_another = input("\nView another record? (y/n): ").strip().lower()
            if view_another != 'y':
                break

# Update the main_menu function calls to pass admin_mode:
def main_menu(admin_mode=False):
    # Load records from file or use hardcoded data as fallback
    records = load_records_from_file()
    
    while True:
        if admin_mode:
            print("\n=== PGSA Management System - ADMIN MODE ===")
        else:
            print("\n=== Welcome to the PGSA Management System ===")
        print("=== Please select from the choices below ===")
        
        # Display records here (using the persistent records list)
        display_menu_records(records)
        
        # Show different menu options based on admin status
        if admin_mode:
            print("\n1. View/Update/Delete Record")  # Consolidated all record operations
            print("2. Add New Record")
            print("3. Search Records")
            print("4. Save Records to JSON file")
            print("5. Exit Admin Mode")
            print("Q. Exit System")
            
            choice = input(f"\nEnter your choice (1-5 or Q): ")
            
            if choice == '1':
                view_single_record(records, admin_mode=True)  # Handles view, update, AND delete
            elif choice == '2':
                add_new_record(records)
            elif choice == '3':
                search_records(records)
            elif choice == '4':
                save_records_to_file(records)
                input("Press Enter to continue...")
            elif choice == '5':
                # Auto-save when exiting admin mode
                save_records_to_file(records)
                print("Exiting admin mode...")
                return  # Exit admin mode, return to regular menu
            elif choice.upper() == 'Q':
                # Auto-save when exiting system
                save_records_to_file(records)
                print("Goodbye!")
                exit()  # Exit the entire system
            else:
                print("Invalid choice. Please enter a number between 1-5 or Q.")
                input("Press Enter to continue...")
                
        else:  # Regular user mode - view only
            print("\n============")
            print("Menu Options")
            print("============")
            print("\n1. View Record")
            print("2. Search Records")
            print("0. Enter Admin Mode")
            print("Q. Exit")
            
            choice = input(f"\nEnter your choice (1-2, 0, or Q): ")
            
            if choice == '1':
                view_single_record(records, admin_mode=False)
            elif choice == '2':
                search_records(records)
            elif choice == '0':
                if enter_admin_mode():
                    main_menu(admin_mode=True)
            elif choice.upper() == 'Q':
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, 0, or Q.")
                input("Press Enter to continue...")

# Update the update_record function to accept an optional record_id parameter:
def update_record(records, record_id):
    """Update an existing record"""
    print(f"\n=== Update Record ID: {record_id} ===")
    
    # Find the record to update
    found_record = None
    for record in records:
        if str(record.get('request_id', '')).lower() == str(record_id).lower():
            found_record = record
            break
    
    if not found_record:
        print(f"Record with ID {record_id} not found.")
        input("Press Enter to continue...")
        return
    
    # Display current values
    print("Current record details:")
    fields = [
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
        ("MDC Department Contact Name", "mdc_department_contact_name"),
        ("MDC Department Contact Email", "mdc_department_contact_email"),
        ("MDC GIS Contact Name", "mdc_gis_contact_name"),
        ("MDC GIS Contact Email", "mdc_gis_contact_email"),
        ("Last Updated Date", "last_updated_date")
    ]
    
    date_fields = ['request_received_date', 'last_updated_date']
    
    for field_name, field_key in fields:
        value = found_record.get(field_key, 'N/A')
        if field_key in date_fields and value != 'N/A':
            value = format_date_uk(str(value))
        print(f"{field_name}: {value}")
    
    while True:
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
        print("12. Notes")  # New option
        print("13. SWD Issue Date")  # New option
        print("14. Cancel update")  # Updated number
        
        choice = input("Enter your choice (1-14): ").strip()
        
        if choice == '1':
            # Update Organisation Name
            while True:
                new_org_name = input(f"Enter new Organisation Name (current: {found_record.get('org_name', 'N/A')}): ").strip().title()
                if new_org_name and len(new_org_name) <= 30:
                    found_record['org_name'] = new_org_name
                    break
                else:
                    print("Organisation Name is required and must be 30 characters or less.")
        
        elif choice == '2':
            # Update Status with SWD validation
            current_status = found_record.get('status', '')
            print(f"Current status: {current_status}")
            print("Valid statuses:")
            for i, status in enumerate(VALID_STATUSES, 1):
                print(f"{i}. {status}")
            
            while True:
                new_status = input("Enter new status: ").strip()
                if new_status in VALID_STATUSES:
                    # Validate SWD fields when changing status
                    if new_status != "In Progress":
                        current_swd_file = found_record.get('swd_file_name', '')
                        current_swd_date = found_record.get('swd_issue_date', '')
                        
                        if (current_swd_file and new_status in ["Pre-Agreement", "Refused", "Cancelled"]):
                            clear_swd = input(f"Warning: Changing to '{new_status}' status. Clear SWD file details? (y/n): ").strip().lower()
                            if clear_swd == 'y':
                                found_record['swd_file_name'] = ''
                                found_record['swd_issue_date'] = ''
                                found_record['mapping_data_issued'] = False
                                print("SWD details cleared.")
                    
                    found_record['status'] = new_status
                    print(f"Status updated to: {new_status}")
                    break
                else:
                    print(f"Invalid status. Please choose from: {', '.join(VALID_STATUSES)}")
        
        elif choice == '3':
            # Update PGSA Reference
            print(f"\nCurrent PGSA Reference: {found_record.get('pgsa_ref', 'None')}")
            print("Note: Changing the PGSA reference may affect available status options.")
            print("All PGSA references start with 'MDC' followed by 7 alphanumeric characters")
            
            while True:
                pgsa_input = input("Enter new PGSA reference (or leave blank to remove): ").strip().upper()
                if not pgsa_input:
                    # Check if status needs to change due to removing PGSA ref
                    current_status = found_record.get('status', '')
                    if current_status not in ['In Progress', 'Cancelled']:
                        print(f"Warning: Removing PGSA reference will change status from '{current_status}' to 'In Progress' (required for records without PGSA reference).")
                        confirm = input("Do you want to continue? (y/n): ").strip().lower()
                        if confirm == 'y':
                            found_record['pgsa_ref'] = ''
                            found_record['status'] = 'In Progress'
                            # Reset GIS contact to Steven Noel
                            found_record['mdc_gis_contact_name'] = 'Steven Noel'
                            found_record['mdc_gis_contact_email'] = 'snoel@mansfield.gov.uk'
                            print("PGSA reference removed, status changed to 'In Progress', and GIS contact assigned to Steven Noel.")
                            break
                        else:
                            print("PGSA reference update cancelled.")
                            break
                    else:
                        found_record['pgsa_ref'] = ''
                        # Reset GIS contact to Steven Noel
                        found_record['mdc_gis_contact_name'] = 'Steven Noel'
                        found_record['mdc_gis_contact_email'] = 'snoel@mansfield.gov.uk'
                        print("PGSA reference removed and GIS contact assigned to Steven Noel.")
                        break
                else:
                    # Add MDC prefix if not already present
                    if not pgsa_input.startswith('MDC'):
                        pgsa_ref = 'MDC' + pgsa_input
                    else:
                        pgsa_ref = pgsa_input
                    
                    # Validate: exactly 10 characters, starts with MDC, rest alphanumeric
                    if len(pgsa_ref) == 10 and pgsa_ref.startswith('MDC') and pgsa_ref[3:].isalnum():
                        # Check if status needs to change due to adding PGSA ref
                        current_status = found_record.get('status', '')
                        if current_status == 'In Progress':
                            print(f"Warning: Adding PGSA reference will change status from 'In Progress' to 'Approved' (In Progress not allowed with PGSA reference).")
                            confirm = input("Do you want to continue? (y/n): ").strip().lower()
                            if confirm == 'y':
                                found_record['pgsa_ref'] = pgsa_ref
                                found_record['status'] = 'Approved'
                                print(f"PGSA reference set to {pgsa_ref} and status changed to 'Approved'.")
                                break
                            else:
                                print("PGSA reference update cancelled.")
                                break
                        else:
                            found_record['pgsa_ref'] = pgsa_ref
                            print(f"PGSA reference updated to {pgsa_ref}.")
                            break
                    else:
                        print("PGSA reference must be MDC followed by exactly 7 alphanumeric characters (e.g., MDC2026001).")
        
        elif choice == '4':
            # Update Organisation Contact Name
            while True:
                new_contact_name = input(f"Enter new Organisation Contact Name (current: {found_record.get('org_contact_name', 'N/A')}): ").strip().title()
                if new_contact_name and len(new_contact_name) <= 30:
                    found_record['org_contact_name'] = new_contact_name
                    print("Organisation Contact Name updated.")
                    break
                else:
                    print("Contact name is required and must be 30 characters or less.")
        
        elif choice == '5':
            # Update Organisation Contact Email
            new_email = input(f"Enter new Organisation Contact Email (current: {found_record.get('org_contact_email', 'N/A')}): ").strip().lower()
            if new_email:
                found_record['org_contact_email'] = new_email
                print("Organisation Contact Email updated.")
        
        elif choice == '6':
            # Update Contract Value
            while True:
                new_value = input(f"Enter new Contract Value (current: £{found_record.get('contract_value', 'N/A')}): ").strip()
                if new_value.replace('.', '').replace(',', '').isdigit():
                    found_record['contract_value'] = new_value
                    print("Contract Value updated.")
                    break
                else:
                    print("Please enter a valid numeric value.")
        
        elif choice == '7':
            # Update Data Required Details
            new_details = input(f"Enter new Data Required Details (current: {found_record.get('data_required_details', 'N/A')[:50]}...): ").strip()
            if new_details:
                found_record['data_required_details'] = new_details
                print("Data Required Details updated.")
        
        elif choice == '8':
            # Update Data Delivery Format
            valid_formats = ["Shapefile", "GeoJSON", "CSV", "Excel"]
            selected_formats = found_record.get('data_delivery_format', '').split(', ')
            
            while True:
                print(f"\nCurrent formats: {', '.join(selected_formats) if selected_formats[0] else 'None'}")
                print("Select Data Delivery Format(s):")
                
                for i, format_name in enumerate(valid_formats, 1):
                    if format_name in selected_formats:
                        print(f"{i}. UNSELECT {format_name} [SELECTED]")
                    else:
                        print(f"{i}. {format_name}")
                
                print("5. Done")
                
                format_choice = input("Enter your choice: ").strip()
                
                if format_choice == '5':
                    if selected_formats and selected_formats[0]:
                        found_record['data_delivery_format'] = ", ".join([f for f in selected_formats if f])
                        print("Data Delivery Format updated.")
                        break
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
        
        elif choice == '9':
            # Update SWD File Name - REPLACE your existing choice 9 with this new validation
            current_status = found_record.get('status', '')
            if current_status != "In Progress":
                print(f"Error: SWD File Name can only be updated when status is 'In Progress'.")
                print(f"Current status is: {current_status}")
                input("Press Enter to continue...")
                continue
            
            current_filename = found_record.get('swd_file_name', '')
            print(f"Current SWD File Name: {current_filename}")
            new_filename = input("Enter new SWD File Name: ").strip()
            if new_filename:
                found_record['swd_file_name'] = new_filename
                print("SWD File Name updated.")
            else:
                print("No changes made.")
        
        elif choice == '10':
            # Update MDC Department Contact (free text)
            print(f"Current MDC Department Contact: {found_record.get('mdc_department_contact_name', 'N/A')}")
            while True:
                new_mdc_contact = input("Enter new MDC Department Contact Name: ").strip().title()
                if new_mdc_contact and len(new_mdc_contact) <= 30:
                    found_record['mdc_department_contact_name'] = new_mdc_contact
                    
                    # Update email too
                    new_email = input("Enter new MDC Department Contact Email: ").strip().lower()
                    if new_email and '@mansfield.gov.uk' in new_email:
                        found_record['mdc_department_contact_email'] = new_email
                        print("MDC Department Contact updated.")
                        break
                    else:
                        print("Email must be @mansfield.gov.uk format.")
                else:
                    print("Contact name is required and must be 30 characters or less.")
        
        elif choice == '11':
            # Update GIS MDC Officer Assignment
            current_pgsa_ref = found_record.get('pgsa_ref', '')
            gis_officers = [
                ("Steven Noel", "snoel@mansfield.gov.uk"),
                ("Ian Green", "igreen@mansfield.gov.uk"),
                ("Terry White", "twhite@mansfield.gov.uk"),
                ("David Stafford", "dstafford@mansfield.gov.uk")
            ]
            
            if not current_pgsa_ref:
                print("No PGSA reference on file - GIS assignment limited to Steven Noel only.")
                found_record['mdc_gis_contact_name'] = "Steven Noel"
                found_record['mdc_gis_contact_email'] = "snoel@mansfield.gov.uk"
                print("GIS assignment updated to Steven Noel.")
            else:
                print("Select new GIS MDC Officer:")
                for i, (name, email) in enumerate(gis_officers, 1):
                    print(f"{i}. {name}")
                
                while True:
                    officer_choice = input("Enter your choice (1-4): ").strip()
                    if officer_choice in ['1', '2', '3', '4']:
                        selected_name, selected_email = gis_officers[int(officer_choice) - 1]
                        found_record['mdc_gis_contact_name'] = selected_name
                        found_record['mdc_gis_contact_email'] = selected_email
                        print(f"GIS assignment updated to {selected_name}.")
                        break
                    else:
                        print("Invalid choice. Please enter a number between 1-4.")
        
        elif choice == '12':
            # Update Notes
            current_notes = found_record.get('notes', '')
            print(f"Current notes: {current_notes if current_notes else 'None'}")
            new_notes = input("Enter new notes (or leave blank to clear): ").strip()
            found_record['notes'] = new_notes
            print("Notes updated.")
            
        elif choice == '13':
            # Update SWD Issue Date - REPLACE your existing choice 13 with this new validation
            current_status = found_record.get('status', '')
            if current_status != "In Progress":
                print(f"Error: SWD Issue Date can only be updated when status is 'In Progress'.")
                print(f"Current status is: {current_status}")
                print("Hint: Change status to 'In Progress' first if you need to issue mapping data.")
                input("Press Enter to continue...")
                continue
            
            while True:
                new_date = input("Enter SWD Issue Date (DD/MM/YYYY) or leave blank to clear: ").strip()
                if not new_date:
                    found_record['swd_issue_date'] = ''
                    found_record['mapping_data_issued'] = False
                    print("SWD Issue Date cleared.")
                    break
                try:
                    date_obj = datetime.strptime(new_date, '%d/%m/%Y')
                    found_record['swd_issue_date'] = date_obj.strftime('%Y-%m-%d')
                    found_record['mapping_data_issued'] = True
                    # Ask if status should be updated to Live
                    update_status = input("SWD data has been issued. Update status to 'Live'? (y/n): ").strip().lower()
                    if update_status == 'y':
                        found_record['status'] = 'Live'
                        print("Status updated to 'Live'.")
                    print(f"SWD Issue Date updated to {new_date}")
                    break
                except ValueError:
                    print("Invalid date format. Please use DD/MM/YYYY.")
                    
        elif choice == '14':
            # Cancel update
            print("Update cancelled.")
            return
            
        else:
            print("Invalid choice. Please enter a number between 1-14.")
            input("Press Enter to continue...")
        
        # Update the last updated date with time
        found_record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        print("\nRecord updated successfully!")
        
        # Ask if user wants to make another update
        another_update = input("Would you like to make another update to this record? (y/n): ").strip().lower()
        if another_update != 'y':
            break
    
    input("Press Enter to continue...")

def delete_record(records, record_id):
    """Delete a record from the records list"""
    print(f"\n=== Delete Record ID: {record_id} ===")
    
    # Find the record to delete
    found_record = None
    record_index = None
    for i, record in enumerate(records):
        if str(record.get('request_id', '')).lower() == str(record_id).lower():
            found_record = record
            record_index = i
            break
    
    if not found_record:
        print(f"Record with ID {record_id} not found.")
        input("Press Enter to continue...")
        return False
    
    # Display the record to be deleted
    print("Record to be deleted:")
    print("-" * 50)
    
    fields_to_show = [
        ("Request ID", "request_id"),
        ("Organisation Name", "org_name"),
        ("Status", "status"),
        ("PGSA Reference", "pgsa_ref"),
        ("Organisation Contact Name", "org_contact_name"),
        ("Contract Value", "contract_value"),
        ("Last Updated", "last_updated_date")
    ]
    
    for field_name, field_key in fields_to_show:
        value = found_record.get(field_key, 'N/A')
        if field_key == 'last_updated_date' and value != 'N/A':
            value = format_date_uk(str(value))
        elif field_key == 'contract_value' and value != 'N/A':
            value = f"£{value}"
        print(f"{field_name}: {value}")
    
    print("-" * 50)
    
    # Confirm deletion
    while True:
        confirm = input(f"\nAre you sure you want to delete record ID {record_id}? This action cannot be undone. (yes/no): ").strip().lower()
        
        if confirm in ['yes', 'y']:
            # Remove the record from the list
            records.pop(record_index)
            
            # Save the updated records to file
            save_records_to_file(records)
            
            print(f"\nRecord ID {record_id} has been successfully deleted.")
            input("Press Enter to continue...")
            return True
            
        elif confirm in ['no', 'n']:
            print("Delete operation cancelled.")
            input("Press Enter to continue...")
            return False
            
        else:
            print("Please enter 'yes' or 'no'.")

def enter_admin_mode():
    print("Please enter the admin password to access admin mode.")
    input_password = input("Enter password: ")
    if input_password == "admin123":  # Simple hardcoded password for demonstration
        print("Access granted. Welcome to admin mode!")
        return True
    else:
        print("Access denied. Incorrect password.")
        input("Press Enter to continue...")
        return False
    
# Function to add a record when in Admin mode
def add_new_record(records):
    print("\n=== Add New Record ===")
    new_record = {}
        
    # Collecting all necessary fields for a new record
    existing_ids = [r.get('request_id', 0) for r in records if isinstance(r.get('request_id', 0), int)] # Auto generate next available request_id based on existing records
    new_record['request_id'] = max(existing_ids) + 1 if existing_ids else 1  # Increment max ID or start at 1
    
    # Org name is a required field while loop means the system will keep asking until something is entered. Max chars is 30
    while True:
        org_name = input("Enter Organisation Name (required, max 30 chars): ").strip().title()
        if org_name and len(org_name) <= 30:
            new_record['org_name'] = org_name
            break
        else:
            print("Organisation Name is required. Please enter a valid name.")
    
    # Update 3rd March 2026 - Adding new record should default to In Progress. The status can be updated after if required.
        # Status defaults to "In Progress" - no user input needed
    new_record['status'] = 'In Progress'

    # Status should be one of the predefined options. Default is "In Progress" 1. In Progress, 2. Approved, 3. Ended, 4. Rejected
    # while True:
    #     print("\nSelect Status:")
    #     print("1. In Progress")
    #     print("2. Approved")
    #     print("3. Ended")
    #     print("4. Rejected")
    #     
    #     status_choice = input("Enter your choice (1-4): ").strip()
    #     
    #     status_map = {
    #         '1': 'In Progress',
    #         '2': 'Approved',
    #         '3': 'Ended',
    #         '4': 'Rejected'
    #     }
    #     
    #     if status_choice in status_map:
    #         new_record['status'] = status_map[status_choice]
    #         break
    #     else:
    #         print("Invalid choice. Please enter a number between 1-4.")
        
    # Received date is required and defaults to today's date if left blank. Received date cannot be in the future. The system will keep asking until a valid date is entered or the user leaves it blank to use today's date
    while True:
        request_received_date = input("Enter Request Received Date (DD/MM/YYYY) or leave blank for today's date: ").strip()
        if not request_received_date:
            new_record['request_received_date'] = datetime.now().strftime('%Y-%m-%d')  # Use today's date
            break
        try:
            received_date_obj = datetime.strptime(request_received_date, '%d/%m/%Y')
            if received_date_obj > datetime.now():
                print("Received date cannot be in the future. Please enter a valid date.")
                continue
            new_record['request_received_date'] = received_date_obj.strftime('%Y-%m-%d')  # Store in standard format
            break
        except ValueError:
            print("Invalid date format. Please enter the date in DD/MM/YYYY format or leave blank for today's date.")

        # PGSA Reference - optional, 10 alphanumeric characters starting with MDC if provided
    while True:
        print("Note: All PGSA references start with 'MDC' followed by 7 alphanumeric characters")
        pgsa_input = input("Enter the PGSA reference number if known or leave blank for a new agreement: ").strip().upper()
        if not pgsa_input:  # Blank is allowed
            new_record['pgsa_ref'] = ''
            break
        else:
            # Add MDC prefix if not already present
            if not pgsa_input.startswith('MDC'):
                pgsa_ref = 'MDC' + pgsa_input
            else:
                pgsa_ref = pgsa_input
            
            # Validate: exactly 10 characters, starts with MDC, rest alphanumeric
            if len(pgsa_ref) == 10 and pgsa_ref.startswith('MDC') and pgsa_ref[3:].isalnum():
                new_record['pgsa_ref'] = pgsa_ref
                print(f"PGSA reference set to: {pgsa_ref}")
                break
            else:
                print("PGSA reference must be MDC followed by exactly 7 alphanumeric characters (e.g., MDC2026001).")

    # Org contact email is required and must be a valid email format. The system will keep asking until a valid email is entered. Max chars is 30. All lowercase for consistency
    while True:
        org_contact_email = input("Enter Organisation Contact Email (required, valid email format, max 30 chars): ").strip().lower()
        if org_contact_email and "@" in org_contact_email and "." in org_contact_email and len(org_contact_email) <= 30:
            new_record['org_contact_email'] = org_contact_email
            break
        else:
            print("Invalid email format. Please enter a valid email address with up to 30 characters.")
    

    # Contract value must be a positive number. The system will keep asking until a valid number is entered. Max chars is 15 (to allow for large numbers with commas)
    while True:
        contract_value = input("Enter Contract Value (required, positive number, max 15 chars): ").strip()
        if contract_value and contract_value.replace(',', '').isdigit() and len(contract_value) <= 15:
            new_record['contract_value'] = contract_value
            break
        else:
            print("Invalid contract value. Please enter a positive number with up to 15 characters.")
    
    # Data required details is required. Max chars is 100
    while True:
        data_required_details = input("Enter Data Required Details (required, max 100 chars): ").strip()
        if data_required_details and len(data_required_details) <= 100:
            new_record['data_required_details'] = data_required_details
            break
        else:
            print("Data Required Details must be 100 characters or less. Please enter a shorter description.") 
    
        # Data delivery format is required. Can select multiple formats which will be auto separated by commas. Formats should be from a predefined list (Shapefile, GeoJSON, CSV, Excel). The system will keep asking until at least one valid format is entered
    # 1. Shapefile, 2. GeoJSON, 3. CSV, 4. Excel, 5. Done (to finish entering formats)
    valid_formats = ["Shapefile", "GeoJSON", "CSV", "Excel"]
    selected_formats = []
    while True:
        print("\nSelect Data Delivery Format(s) (enter the number corresponding to the format, or 5 when done):")
        
        # Display options with visual indicators
        for i, format_name in enumerate(valid_formats, 1):
            if format_name in selected_formats:
                print(f"{i}. UNSELECT {format_name} [SELECTED]")
            else:
                print(f"{i}. {format_name}")
        
        print("5. Done")
        
        format_choice = input("Enter your choice: ").strip()
        
        if format_choice == '5':
            if selected_formats:
                new_record['data_delivery_format'] = ", ".join(selected_formats)
                break
            else:
                print("Please select at least one data delivery format before finishing.")
                continue
        elif format_choice in ['1', '2', '3', '4']:
            chosen_format = valid_formats[int(format_choice) - 1]
            if chosen_format not in selected_formats:
                # Add the format
                selected_formats.append(chosen_format)
                print(f"{chosen_format} has been selected.")
            else:
                # Remove the format (unselect)
                selected_formats.remove(chosen_format)
                print(f"{chosen_format} has been unselected.")
        else:
            print("Invalid choice. Please enter a number between 1-5.")
    
    # SWD File Name - only allow if status will be "In Progress"
    while True:
        status = input("Enter Status (Pre-Agreement/In Progress/Live/Ended/Refused/Cancelled): ").strip()
        if status in VALID_STATUSES:
            new_record['status'] = status
            break
        else:
            print(f"Invalid status. Valid options are: {', '.join(VALID_STATUSES)}")
    
    # SWD File Name - conditional based on status
    if new_record['status'] == "In Progress":
        swd_filename = input("Enter SWD File Name (optional): ").strip()
        new_record['swd_file_name'] = swd_filename
        
        # Ask about SWD Issue Date only if status is "In Progress"
        issue_date = input("Enter SWD Issue Date (DD/MM/YYYY) if data already issued, or leave blank: ").strip()
        if issue_date:
            try:
                date_obj = datetime.strptime(issue_date, '%d/%m/%Y')
                new_record['swd_issue_date'] = date_obj.strftime('%Y-%m-%d')
                new_record['mapping_data_issued'] = True
                # Suggest updating to Live status
                update_to_live = input("SWD data has been issued. Set status to 'Live' instead? (y/n): ").strip().lower()
                if update_to_live == 'y':
                    new_record['status'] = 'Live'
            except ValueError:
                print("Invalid date format. SWD Issue Date not set.")
                new_record['swd_issue_date'] = ''
                new_record['mapping_data_issued'] = False
        else:
            new_record['swd_issue_date'] = ''
            new_record['mapping_data_issued'] = False
    else:
        # For statuses other than "In Progress", don't allow SWD details
        print("Note: SWD File Name and Issue Date are only applicable for 'In Progress' status.")
        new_record['swd_file_name'] = ''
        new_record['swd_issue_date'] = ''
        new_record['mapping_data_issued'] = False

    # MDC Department Contact - free text entry (not the same as GIS contact)
    while True:
        mdc_contact_name = input("Enter MDC Department Contact Name (required, max 30 chars): ").strip().title()
        if mdc_contact_name and len(mdc_contact_name) <= 30:
            new_record['mdc_department_contact_name'] = mdc_contact_name
            break
        else:
            print("MDC Department Contact Name is required and must be 30 characters or less.")
    
    # MDC Department Contact Email - auto-format from name
    while True:
        mdc_contact_email = input("Enter MDC Department Contact Email").strip().lower()
        if mdc_contact_email and '@mansfield.gov.uk' in mdc_contact_email:
            new_record['mdc_department_contact_email'] = mdc_contact_email
            break
        elif mdc_contact_name:
            # Auto-suggest format based on entered name
            name_parts = mdc_contact_name.split()
            if len(name_parts) >= 2:
                suggested_email = f"{name_parts[0][0].lower()}{name_parts[-1].lower()}@mansfield.gov.uk"
                print(f"Suggested format: {suggested_email}")
            print("Email must be in format: name@mansfield.gov.uk")
        else:
            print("Please enter a valid email address.")

    # GIS MDC Contact Officer selection - depends on whether PGSA reference was provided
    gis_officers = [
        ("Steven Noel", "snoel@mansfield.gov.uk"),
        ("Ian Green", "igreen@mansfield.gov.uk"),
        ("Terry White", "twhite@mansfield.gov.uk"),
        ("David Stafford", "dstafford@mansfield.gov.uk")
    ]
    
    if not new_record.get('pgsa_ref'):
        # No PGSA reference - default to Steven Noel, no choice given
        new_record['mdc_gis_contact_name'] = "Steven Noel"
        new_record['mdc_gis_contact_email'] = "snoel@mansfield.gov.uk"
        print("No PGSA reference exists - Assigning case to Steven Noel.")
    else:
        # PGSA reference exists - allow choice from all officers
        while True:
            print("\nSelect GIS MDC Officer to assign this task:")
            for i, (name, email) in enumerate(gis_officers, 1):
                print(f"{i}. {name}")
            
            choice = input("Enter your choice (1-4): ").strip()
            
            if choice in ['1', '2', '3', '4']:
                selected_name, selected_email = gis_officers[int(choice) - 1]
                new_record['mdc_gis_contact_name'] = selected_name
                new_record['mdc_gis_contact_email'] = selected_email
                print(f"GIS task assigned to {selected_name}.")
                break
            else:
                print("Invalid choice. Please enter a number between 1-4.")

    new_record['notes'] = ''
    new_record['swd_issue_date'] = ''
    new_record['mapping_data_issued'] = False
    
    # Set timestamp
    new_record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Add the new record to the records list
    records.append(new_record)
    
    # Save records to file
    save_records_to_file(records)
    
    print("New record added successfully!")
    input("Press Enter to continue...")

    
 



main_menu()