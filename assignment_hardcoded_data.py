def create_hardcoded_data():
    records = [
        {
            "request_id": 1,
            "org_name": "Land Solutions Ltd",
            "status": "Live",  # Has mapping data issued
            "request_received_date": "2026-01-05",
            "pgsa_ref": "MDC2026001",  # Has PGSA ref for Live status
            "org_contact_name": "John Smith",
            "org_contact_email": "john@landsolutions.com",
            "contract_value": "15000",
            "data_required_details": "Topographic survey data for urban planning.",
            "data_delivery_format": "Shapefile",
            "swd_file_name": "landsurvey_2026.swd",
            "mdc_department_contact_name": "Alice Johnson",
            "mdc_department_contact_email": "ajohnson@mansfield.gov.uk",
            "mdc_gis_contact_name": "Ian Green",  # Non-Steven officer for PGSA cases
            "mdc_gis_contact_email": "igreen@mansfield.gov.uk",
            "last_updated_date": "2026-01-08 14:30:22",
            "notes": "",
            "swd_issue_date": "2026-01-07",  # Has issue date for Live status
            "mapping_data_issued": True  # True for Live status
        },
        {
            "request_id": 2,
            "org_name": "Green Energy Consultants",
            "status": "In Progress",  # Has PGSA but no mapping data yet
            "request_received_date": "2026-01-03",
            "pgsa_ref": "MDC2026002",  # Has PGSA ref
            "org_contact_name": "Sarah Williams",
            "org_contact_email": "sarah@greenenergy.co.uk",
            "contract_value": "22500",
            "data_required_details": "Environmental impact assessment data including flood zones.",
            "data_delivery_format": "GeoJSON",
            "swd_file_name": "environmental_zones_2026.swd",
            "mdc_department_contact_name": "David Chen",
            "mdc_department_contact_email": "dchen@mansfield.gov.uk",
            "mdc_gis_contact_name": "Terry White",  # Non-Steven officer
            "mdc_gis_contact_email": "twhite@mansfield.gov.uk",
            "last_updated_date": "2026-01-07 09:15:45",
            "notes": "",
            "swd_issue_date": "",  # No issue date for In Progress
            "mapping_data_issued": False  # False for In Progress
        },
        {
            "request_id": 3,
            "org_name": "Infrastructure Planning Associates",
            "status": "Ended",  # Final status
            "request_received_date": "2026-01-02",
            "pgsa_ref": "MDC2025003",  # Had PGSA ref
            "org_contact_name": "Michael Thompson",
            "org_contact_email": "m.thompson@infra-plan.com",
            "contract_value": "18750",
            "data_required_details": "Road network data and traffic flow patterns.",
            "data_delivery_format": "Shapefile, CSV",
            "swd_file_name": "road_network_2026.swd",
            "mdc_department_contact_name": "Rachel Green",
            "mdc_department_contact_email": "rgreen@mansfield.gov.uk",
            "mdc_gis_contact_name": "David Stafford",  # Non-Steven officer
            "mdc_gis_contact_email": "dstafford@mansfield.gov.uk",
            "last_updated_date": "2026-01-06 16:22:10",
            "notes": "Project completed successfully. All deliverables provided.",
            "swd_issue_date": "2025-12-15",  # Had been issued before ending
            "mapping_data_issued": True  # Was issued before ending
        },
        {
            "request_id": 4,
            "org_name": "Urban Development Corp",
            "status": "Pre-Agreement",  # New request, no PGSA yet
            "request_received_date": "2026-01-01",
            "pgsa_ref": "",  # No PGSA ref for Pre-Agreement
            "org_contact_name": "Lisa Rodriguez",
            "org_contact_email": "lisa.rodriguez@urbancorp.co.uk",
            "contract_value": "31200",
            "data_required_details": "Property boundaries and zoning regulations.",
            "data_delivery_format": "Shapefile",
            "swd_file_name": "",
            "mdc_department_contact_name": "Mark Taylor",
            "mdc_department_contact_email": "mtaylor@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",  # Steven for Pre-Agreement
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2026-01-05 11:45:33",
            "notes": "",
            "swd_issue_date": "",  # No issue date for Pre-Agreement
            "mapping_data_issued": False  # False for Pre-Agreement
        },
        {
            "request_id": 5,
            "org_name": "Utilities Mapping Services",
            "status": "Live",
            "request_received_date": "2025-12-28",
            "pgsa_ref": "MDC2025004",
            "org_contact_name": "Thomas Clarke",
            "org_contact_email": "tom.clarke@utilities-map.com",
            "contract_value": "12800",
            "data_required_details": "Underground utility networks including water and gas.",
            "data_delivery_format": "Shapefile, GeoJSON",
            "swd_file_name": "utilities_network_2025.swd",
            "mdc_department_contact_name": "Jennifer White",
            "mdc_department_contact_email": "jwhite@mansfield.gov.uk",
            "mdc_gis_contact_name": "Ian Green",
            "mdc_gis_contact_email": "igreen@mansfield.gov.uk",
            "last_updated_date": "2026-01-04 13:20:15",
            "notes": "",
            "swd_issue_date": "2026-01-02",
            "mapping_data_issued": True
        },
        {
            "request_id": 6,
            "org_name": "Archaeological Research Institute",
            "status": "Refused",  # Agreement was refused
            "request_received_date": "2025-12-20",
            "pgsa_ref": "",  # No PGSA ref for refused
            "org_contact_name": "Dr. Amanda Foster",
            "org_contact_email": "a.foster@arch-research.ac.uk",
            "contract_value": "8500",
            "data_required_details": "Historical site locations for heritage assessment.",
            "data_delivery_format": "KML",
            "swd_file_name": "",
            "mdc_department_contact_name": "Paul Martinez",
            "mdc_department_contact_email": "pmartinez@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",  # Steven for refused cases
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2026-01-03 10:30:45",
            "notes": "Request refused - insufficient commercial justification for data access.",
            "swd_issue_date": "",  # No issue date for refused
            "mapping_data_issued": False
        },
        {
            "request_id": 7,
            "org_name": "Transport Consultancy Group",
            "status": "In Progress",
            "request_received_date": "2025-12-15",
            "pgsa_ref": "MDC2025005",
            "org_contact_name": "Kevin Murphy",
            "org_contact_email": "kevin@transport-group.co.uk",
            "contract_value": "19900",
            "data_required_details": "Public transport routes and cycling infrastructure.",
            "data_delivery_format": "GeoJSON, CSV",
            "swd_file_name": "transport_network_2025.swd",
            "mdc_department_contact_name": "Laura Scott",
            "mdc_department_contact_email": "lscott@mansfield.gov.uk",
            "mdc_gis_contact_name": "Terry White",
            "mdc_gis_contact_email": "twhite@mansfield.gov.uk",
            "last_updated_date": "2026-01-02 15:45:20",
            "notes": "",
            "swd_issue_date": "",
            "mapping_data_issued": False
        },
        {
            "request_id": 8,
            "org_name": "Environmental Sciences Ltd",
            "status": "Cancelled",  # Was cancelled after being In Progress
            "request_received_date": "2025-12-10",
            "pgsa_ref": "",  # PGSA ref cleared when cancelled
            "org_contact_name": "Dr. Rebecca Johnson",
            "org_contact_email": "r.johnson@enviro-sciences.com",
            "contract_value": "26700",
            "data_required_details": "Air quality monitoring and green space analysis.",
            "data_delivery_format": "Shapefile",
            "swd_file_name": "",
            "mdc_department_contact_name": "Andrew Harris",
            "mdc_department_contact_email": "aharris@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",  # Reset to Steven when cancelled
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2026-01-01 08:30:12",
            "notes": "Cancelled - client requested termination due to budget constraints.",
            "swd_issue_date": "",
            "mapping_data_issued": False
        },
        {
            "request_id": 9,
            "org_name": "Retail Development Partners",
            "status": "Pre-Agreement",
            "request_received_date": "2025-12-05",
            "pgsa_ref": "",
            "org_contact_name": "Charlotte Evans",
            "org_contact_email": "c.evans@retail-dev.co.uk",
            "contract_value": "14300",
            "data_required_details": "Commercial property data and footfall analysis.",
            "data_delivery_format": "CSV, Excel",
            "swd_file_name": "",
            "mdc_department_contact_name": "Steven Clark",
            "mdc_department_contact_email": "sclark@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",  # Steven for Pre-Agreement
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2025-12-30 09:15:30",
            "notes": "",
            "swd_issue_date": "",
            "mapping_data_issued": False
        },
        {
            "request_id": 10,
            "org_name": "Community Housing Alliance",
            "status": "Ended",
            "request_received_date": "2025-11-28",
            "pgsa_ref": "MDC2025006",
            "org_contact_name": "Oliver Bennett",
            "org_contact_email": "oliver@housing-alliance.org.uk",
            "contract_value": "21450",
            "data_required_details": "Housing density data and demographic mapping.",
            "data_delivery_format": "GeoJSON, Shapefile",
            "swd_file_name": "housing_demographics_2025.swd",
            "mdc_department_contact_name": "Victoria Morgan",
            "mdc_department_contact_email": "vmorgan@mansfield.gov.uk",
            "mdc_gis_contact_name": "David Stafford",
            "mdc_gis_contact_email": "dstafford@mansfield.gov.uk",
            "last_updated_date": "2025-12-28 14:22:45",
            "notes": "Successfully completed. Client very satisfied with deliverables.",
            "swd_issue_date": "2025-12-20",
            "mapping_data_issued": True
        },
        {
            "request_id": 11,
            "org_name": "Planning Solutions UK",
            "status": "Pre-Agreement",
            "request_received_date": "2026-02-01",
            "pgsa_ref": "",
            "org_contact_name": "James Mitchell",
            "org_contact_email": "j.mitchell@planningsolutions.co.uk",
            "contract_value": "16800",
            "data_required_details": "Planning applications and development constraints mapping.",
            "data_delivery_format": "Shapefile",
            "swd_file_name": "",
            "mdc_department_contact_name": "Sarah Hughes",
            "mdc_department_contact_email": "shughes@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2026-02-01 10:15:20",
            "notes": "",
            "swd_issue_date": "",
            "mapping_data_issued": False
        },
        {
            "request_id": 12,
            "org_name": "Flood Risk Assessments Ltd",
            "status": "Live",
            "request_received_date": "2025-11-15",
            "pgsa_ref": "MDC2025007",
            "org_contact_name": "Emma Watson",
            "org_contact_email": "e.watson@floodrisk.co.uk",
            "contract_value": "28900",
            "data_required_details": "Flood zone mapping and drainage infrastructure data.",
            "data_delivery_format": "Shapefile, GeoJSON",
            "swd_file_name": "flood_zones_2025.swd",
            "mdc_department_contact_name": "Peter Collins",
            "mdc_department_contact_email": "pcollins@mansfield.gov.uk",
            "mdc_gis_contact_name": "Ian Green",
            "mdc_gis_contact_email": "igreen@mansfield.gov.uk",
            "last_updated_date": "2026-01-20 11:30:15",
            "notes": "",
            "swd_issue_date": "2026-01-18",
            "mapping_data_issued": True
        },
        {
            "request_id": 13,
            "org_name": "Heritage Mapping Consortium",
            "status": "Cancelled",
            "request_received_date": "2025-10-22",
            "pgsa_ref": "",  # Cleared when cancelled
            "org_contact_name": "Dr. Richard Adams",
            "org_contact_email": "r.adams@heritage-mapping.org",
            "contract_value": "11200",
            "data_required_details": "Historic building locations and conservation area boundaries.",
            "data_delivery_format": "KML, Shapefile",
            "swd_file_name": "",
            "mdc_department_contact_name": "Helen Price",
            "mdc_department_contact_email": "hprice@mansfield.gov.uk",
            "mdc_gis_contact_name": "Steven Noel",  # Reset to Steven when cancelled
            "mdc_gis_contact_email": "snoel@mansfield.gov.uk",
            "last_updated_date": "2025-12-15 14:45:30",
            "notes": "Cancelled - project scope changed and no longer requires MDC data.",
            "swd_issue_date": "",
            "mapping_data_issued": False
        }
    ]
    return records