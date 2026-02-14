import assignment_hardcoded_data
from datetime import datetime
import json # to store and load records from a file
import os # for saving and loading data to a file

# Add these functions after your existing imports and functions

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
    """Convert date string to UK format (DD/MM/YYYY)"""
    if not date_string or date_string == '':
        return ''
    
    try:
        # Try to parse common date formats
        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d']:
            try:
                date_obj = datetime.strptime(date_string, fmt)
                return date_obj.strftime('%d/%m/%Y')
            except ValueError:
                continue
        # If no format works, return original string
        return date_string
    except:
        return date_string

def display_menu_records(records, records_per_page=20): # 20 records per page for pagination
    if not records:
        print("No records found.")
        return
    
    # Sort dictionary list by last updated date (newest first). Then ID highest first if dates are the same. If last_updated_date is missing or empty, treat it as the oldest possible date so it appears at the end of the list
    def sort_key(record):
        last_updated = record.get('last_updated_date', '')
        if last_updated:
            try:
                return datetime.strptime(last_updated, '%Y-%m-%d')
            except ValueError:
                pass
        return datetime.min  # Treat missing or invalid dates as the oldest
    
    sorted_records = sorted(records, key=lambda x: (sort_key(x), x.get('request_id', 0)), reverse=True)
        
    total_records = len(sorted_records)
    total_pages = (total_records + records_per_page - 1) // records_per_page  # Calculate total pages
    current_page = 1
    
    while True:
        # Calculate start and end indices for current page
        start_idx = (current_page - 1) * records_per_page
        end_idx = min(start_idx + records_per_page, total_records)
        page_records = sorted_records[start_idx:end_idx]
        
        # Column headers and keys to display
        headers = [
            ("ID", "request_id"),
            ("Organization", "org_name"),
            ("Status", "status"),
            ("Received", "request_received_date"),
            ("PGSA Start", "pgsa_agreement_date"),
            ("PGSA Expiry", "pgsa_expiry_date"),
            ("SWD File", "swd_file_name"),
            ("MDC Contact", "mdc_department_contact_name"),
            ("GIS Contact", "mdc_gis_contact_name"),
            ("Updated", "last_updated_date")
        ]
        
        # Define which columns contain dates
        date_columns = ['request_received_date', 'pgsa_agreement_date', 'pgsa_expiry_date', 'last_updated_date']
        
        # Calculate column widths
        col_widths = []
        for header, key in headers:
            max_width = len(header)
            for record in page_records:
                value = str(record.get(key, ''))
                if key in date_columns:
                    value = format_date_uk(value)
                max_width = max(max_width, len(value))
            col_widths.append(min(max_width + 2, 30))
        
        # Print header
        header_row = ""
        for i, (header, _) in enumerate(headers):
            header_row += header.ljust(col_widths[i])
        print(f"\n{header_row}")
        print("=" * len(header_row))
        
        # Print records for current page
        for record in page_records:
            row = ""
            for i, (_, key) in enumerate(headers):
                value = str(record.get(key, ''))
                if key in date_columns:
                    value = format_date_uk(value)
                if len(value) > col_widths[i] - 2:
                    value = value[:col_widths[i] - 5] + "..."
                row += value.ljust(col_widths[i])
            print(row)
        
        print(f"\nPage {current_page} of {total_pages} | Records {start_idx + 1}-{end_idx} of {total_records}")
        
        if total_pages > 1:
            print("Navigation: [P]revious | [N]ext | [Q]uit pagination")
            nav = input("Enter choice: ").lower()
            
            if nav == 'n' and current_page < total_pages:
                current_page += 1
            elif nav == 'p' and current_page > 1:
                current_page -= 1
            elif nav == 'q':
                break
        else:
            break

# Search function to allow searching by organization name, status, or date range
def search_records(records):
    print("\n=== Search Records ===")
    print("Search by:")
    print("1. Organization Name")
    print("2. Status")
    print("3. Date Range (Received Date)")
    
    choice = input("Enter your choice (1-3): ")
    
    if choice == '1':
        org_name = input("Enter organization name to search: ").lower().strip()
        if not org_name:
            print("Please enter a search term.")
            input("Press Enter to continue...")
            return
            
        # Enhanced fuzzy search - split search terms and find records containing any of the words
        search_terms = org_name.split()
        filtered_records = []
        for r in records:
            org_name_lower = r.get('org_name', '').lower()
            # Match if ANY search term is found in the organization name
            if any(term in org_name_lower for term in search_terms):
                filtered_records.append(r)
        
        if filtered_records:
            print(f"\nFound {len(filtered_records)} matching records:")
            display_menu_records(filtered_records)
            # Allow viewing specific record from search results
            print("\nOptions:")
            print("1. View specific record by ID")
            print("2. Return to main menu")
            
            option = input("Enter your choice (1-2): ")
            if option == '1':
                view_single_record(records)
        else:
            print("No matching records found.")
        input("Press Enter to continue...")
        
    elif choice == '2':
        print("\nSelect status to search for:")
        print("1. In Progress")
        print("2. Approved") 
        print("3. Ended")
        print("4. Rejected")
        
        status_choice = input("Enter your choice (1-4): ")
        
        # Map choice to actual status value
        status_map = {
            '1': 'In Progress',
            '2': 'Approved',
            '3': 'Ended',
            '4': 'Rejected'
        }
        
        if status_choice in status_map:
            selected_status = status_map[status_choice]
            filtered_records = [r for r in records if r.get('status', '') == selected_status]
            
            if filtered_records:
                print(f"\nFound {len(filtered_records)} records with status '{selected_status}':")
                display_menu_records(filtered_records)
                # Allow viewing specific record from search results
                print("\nOptions:")
                print("1. View specific record by ID")
                print("2. Return to main menu")
                
                option = input("Enter your choice (1-2): ")
                if option == '1':
                    view_single_record(records)
            else:
                print(f"No records found with status '{selected_status}'.")
        else:
            print("Invalid choice. Please enter a number between 1-4.")
        
        input("Press Enter to continue...")
        
    elif choice == '3':
        while True:  # Loop until valid dates are entered or user quits
            start_date = input("Enter start date (DD/MM/YYYY) or 'q' to return to menu: ").strip()
            
            if start_date.lower() == 'q':
                return
            
            if not start_date:
                print("Please enter a start date.")
                continue
                
            try:
                start_date_obj = datetime.strptime(start_date, '%d/%m/%Y')
                break  # Valid start date, exit loop
            except ValueError:
                print("Invalid date format. Please use DD/MM/YYYY format (e.g., 25/12/2023).")
                continue
        
        while True:  # Loop until valid end date is entered or user quits
            end_date = input("Enter end date (DD/MM/YYYY) or 'q' to quit: ").strip()
            
            if end_date.lower() == 'q':
                return
                
            if not end_date:
                print("Please enter an end date.")
                continue
                
            try:
                end_date_obj = datetime.strptime(end_date, '%d/%m/%Y')
                
                # Check if end date is on or after start date
                if end_date_obj < start_date_obj:
                    print("End date must be on or after the start date.")
                    print(f"Start date: {start_date}")
                    print(f"End date: {end_date}")
                    continue
                
                break  # Valid end date, exit loop
            except ValueError:
                print("Invalid date format. Please use DD/MM/YYYY format (e.g., 25/12/2023).")
                continue
        
        # Both dates are valid, proceed with search
        filtered_records = []
        for r in records:
            received_date_str = r.get('request_received_date', '')
            if received_date_str:
                try:
                    # Parse the stored date (could be in various formats)
                    for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y/%m/%d']:
                        try:
                            received_date_obj = datetime.strptime(received_date_str, fmt)
                            # Check if the date falls within the range
                            if start_date_obj <= received_date_obj <= end_date_obj:
                                filtered_records.append(r)
                            break  # Exit format loop once we successfully parse the date
                        except ValueError:
                            continue
                except:
                    continue
                    
        if filtered_records:
            print(f"\nFound {len(filtered_records)} records between {start_date} and {end_date}:")
            display_menu_records(filtered_records)
            # Allow viewing specific record from search results
            print("\nOptions:")
            print("1. View specific record by ID")
            print("2. Return to main menu")
            
            option = input("Enter your choice (1-2): ")
            if option == '1':
                view_single_record(records)
        else:
            print(f"No records found between {start_date} and {end_date}.")
            
        input("Press Enter to continue...")
        
    else:
        print("Invalid choice. Please enter a number between 1-3.")
        input("Press Enter to continue...")

def view_single_record(records):
    """View a single record by ID"""
    print("\n=== View Single Record ===")
    record_id = input("Enter the Record ID to view: ").strip()
    
    if not record_id:
        print("Please enter a Record ID.")
        input("Press Enter to continue...")
        return
    
    # Find the record with matching ID
    found_record = None
    for record in records:
        if str(record.get('request_id', '')).lower() == record_id.lower():
            found_record = record
            break
    
    if found_record:
        print(f"\n=== Record Details for ID: {record_id} ===")
        
        # Display all fields in a readable format
        fields = [
            ("Request ID", "request_id"),
            ("Organization Name", "org_name"),
            ("Status", "status"),
            ("Request Received Date", "request_received_date"),
            ("PGSA Agreement Date", "pgsa_agreement_date"),
            ("PGSA Expiry Date", "pgsa_expiry_date"),
            ("Organization Contact Name", "org_contact_name"),
            ("Organization Contact Email", "org_contact_email"),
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
        
        # Define which fields contain dates
        date_fields = ['request_received_date', 'pgsa_agreement_date', 'pgsa_expiry_date', 'last_updated_date']
        
        for field_name, field_key in fields:
            value = found_record.get(field_key, 'N/A')
            if field_key in date_fields and value != 'N/A':
                value = format_date_uk(str(value))
            print(f"{field_name:<30}: {value}")
        
    else:
        print(f"No record found with ID: {record_id}")
    
    input("Press Enter to continue...")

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
            print("\n1. View Record")  
            print("2. Add New Record")
            print("3. Update Record")
            print("4. Delete Record")
            print("5. Search Records")
            print("6. Save Records")  # Add save option back
            print("7. Exit Admin Mode")
            print("Q. Exit System")
            
            choice = input(f"\nEnter your choice (1-7 or Q): ")
            
            if choice == '1':
                view_single_record(records)            
            elif choice == '2':
                add_new_record(records)  # Pass the persistent records list
            elif choice == '3':
                # update_record(records)  # Uncomment when implemented
                print("Update record functionality - coming soon!")
                input("Press Enter to continue...")
            elif choice == '4':
                # delete_record(records)  # Uncomment when implemented
                print("Delete record functionality - coming soon!")
                input("Press Enter to continue...")
            elif choice == '5':
                search_records(records)
            elif choice == '6':
                save_records_to_file(records)
                input("Press Enter to continue...")
            elif choice == '7':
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
                print("Invalid choice. Please enter a number between 1-7 or Q.")
                input("Press Enter to continue...")
                
        else:  # Regular user mode - view only
            print("\n1. View Record")
            print("2. Search Records")
            print("0. Enter Admin Mode")
            print("Q. Exit")
            
            choice = input(f"\nEnter your choice (1-2, 0, or Q): ")
            
            if choice == '1':
                view_single_record(records)
            elif choice == '2':
                search_records(records)
            elif choice == '0':
                if enter_admin_mode():
                    main_menu(admin_mode=True)  # Switch to admin mode with same records
            elif choice.upper() == 'Q':
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter 1, 2, 0, or Q.")
                input("Press Enter to continue...")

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
        org_name = input("Enter Organization Name (required, max 30 chars): ").strip()
        if org_name and len(org_name) <= 30:
            new_record['org_name'] = org_name
            break
        else:
            print("Organization Name is required. Please enter a valid name.")
    # Status should be one of the predefined options. Default is "In Progress" 1. In Progress, 2. Approved, 3. Ended, 4. Rejected
    while True:
        print("\nSelect Status:")
        print("1. In Progress")
        print("2. Approved")
        print("3. Ended")
        print("4. Rejected")
        
        status_choice = input("Enter your choice (1-4): ").strip()
        
        status_map = {
            '1': 'In Progress',
            '2': 'Approved',
            '3': 'Ended',
            '4': 'Rejected'
        }
        
        if status_choice in status_map:
            new_record['status'] = status_map[status_choice]
            break
        else:
            print("Invalid choice. Please enter a number between 1-4.")
        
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

    # PGSA agreement and expiry dates are optional but if entered must be in the correct format. The system will keep asking until a valid date is entered or the user leaves it blank
    while True:
        pgsa_agreement_date = input("Enter PGSA Agreement Date (DD/MM/YYYY) or leave blank: ").strip()
        if not pgsa_agreement_date:
            new_record['pgsa_agreement_date'] = ''
            break
        try:
            pgsa_agreement_date_obj = datetime.strptime(pgsa_agreement_date, '%d/%m/%Y')
            new_record['pgsa_agreement_date'] = pgsa_agreement_date_obj.strftime('%Y-%m-%d')  # Store in standard format
            break
        except ValueError:
            print("Invalid date format. Please enter the date in DD/MM/YYYY format or leave blank.")
    
    while True:
        pgsa_expiry_date = input("Enter PGSA Expiry Date (DD/MM/YYYY) or leave blank: ").strip()
        if not pgsa_expiry_date:
            new_record['pgsa_expiry_date'] = ''
            break
        try:
            datetime.strptime(pgsa_expiry_date, '%d/%m/%Y')
            new_record['pgsa_expiry_date'] = pgsa_expiry_date
            break
        except ValueError:
            print("Invalid date format. Please enter the date in DD/MM/YYYY format or leave blank.")
    
    # Org contact name is required. Max chars is 30. Capitalize each word for consistency
    while True:
        org_contact_name = input("Enter Organization Contact Name (required, max 30 chars): ").strip().title()
        if org_contact_name and len(org_contact_name) <= 30:
            new_record['org_contact_name'] = org_contact_name
            break
        else:            
            print("Organization Contact Name must be 30 characters or less. Please enter a shorter name.") 

    # Org contact email is required and must be a valid email format. The system will keep asking until a valid email is entered. Max chars is 30. All lowercase for consistency
    while True:
        org_contact_email = input("Enter Organization Contact Email (required, valid email format, max 30 chars): ").strip().lower()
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
        print("1. Shapefile")
        print("2. GeoJSON")
        print("3. CSV")
        print("4. Excel")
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
                selected_formats.append(chosen_format)
            else:
                print(f"{chosen_format} has already been selected.")
        else:
            print("Invalid choice. Please enter a number between 1-5.")
    
    # SWD file name is not required yet but if entered must be 30 characters or less. Whatever the customer enters append .swd to the end of it unless it already ends with .swd or has been left blank. 
    while True:
        swd_file_name = input("Enter SWD File Name: ").strip().lower()
        if swd_file_name and len(swd_file_name) <= 30:
            if not swd_file_name.lower().endswith('.swd'):
                swd_file_name += '.swd'
            new_record['swd_file_name'] = swd_file_name
            break
        elif not swd_file_name:
                new_record['swd_file_name'] = ''
                break
        else:
            print("SWD File Name must be 30 characters or less. Please enter a shorter name.")
            continue

    # MDC department contact name is required. Max chars is 30. Capitalize each word for consistency
    while True:
        mdc_department_contact_name = input("Enter MDC Department Contact Name: ").strip().title()
        if mdc_department_contact_name and len(mdc_department_contact_name) <= 30:
            new_record['mdc_department_contact_name'] = mdc_department_contact_name
            break
        else:
            print("MDC Department Contact Name must be 30 characters or less. Please enter a shorter name.")

    
    # MDC department contact email is required and must be a valid email format. The system will keep asking until a valid email is entered. Max chars is 30
    while True:
        mdc_department_contact_email = input("Enter MDC Department Contact Email: ").strip().lower()
        if mdc_department_contact_email and "@" in mdc_department_contact_email and "." in mdc_department_contact_email and len(mdc_department_contact_email) <= 30:
            new_record['mdc_department_contact_email'] = mdc_department_contact_email
            break
        else:
            print("Invalid email format. Please enter a valid email address.")
    # MDC GIS contact name is required. Max chars is 30. Capitalize each word for consistency
    while True:
        mdc_gis_contact_name = input("Enter MDC GIS Contact Name: ").strip().title()
        if mdc_gis_contact_name and len(mdc_gis_contact_name) <= 30:
            new_record['mdc_gis_contact_name'] = mdc_gis_contact_name
            break
        else:
            print("MDC GIS Contact Name must be 30 characters or less. Please enter a shorter name.")
       
    # MDC GIS contact email is required and must be a valid email format. The system will keep asking until a valid email is entered. Max chars is 30
    while True:
        mdc_gis_contact_email = input("Enter MDC GIS Contact Email: ").strip().lower()
        if mdc_gis_contact_email and "@" in mdc_gis_contact_email and "." in mdc_gis_contact_email and len(mdc_gis_contact_email) <= 30:
            new_record['mdc_gis_contact_email'] = mdc_gis_contact_email
            break
        else:
            print("Invalid email format. Please enter a valid email address.")
            continue
    new_record['last_updated_date'] = datetime.now().strftime('%Y-%m-%d')  # Set last updated date to today

     # when successfully collected all fields print the new record details and add the record
    print("\nNew record details:")
    for key, value in new_record.items():
        if key in ['request_received_date', 'pgsa_agreement_date', 'pgsa_expiry_date', 'last_updated_date']:
            value = format_date_uk(str(value))
        print(f"{key}: {value}")
    
        # Add the record to the list
    records.append(new_record)
    print("New record added successfully!")
    
    # Auto-save after adding a record
    save_records_to_file(records)
    input("Press Enter to continue...")


main_menu()