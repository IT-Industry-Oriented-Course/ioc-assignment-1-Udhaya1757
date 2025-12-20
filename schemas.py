"""
FHIR-style JSON Schemas for Healthcare API Functions
These schemas define the structure of inputs and outputs for each tool.
"""

# Patient Search Schema
PATIENT_SEARCH_SCHEMA = {
    "name": "search_patient",
    "description": "Search for a patient by name, ID, or other identifiers. Returns patient demographic information.",
    "parameters": {
        "type": "object",
        "properties": {
            "patient_name": {
                "type": "string",
                "description": "Full or partial name of the patient to search for"
            },
            "patient_id": {
                "type": "string",
                "description": "Unique patient identifier (MRN or similar)"
            },
            "date_of_birth": {
                "type": "string",
                "description": "Patient date of birth in YYYY-MM-DD format"
            }
        },
        "required": []
    }
}

# Insurance Eligibility Schema
INSURANCE_ELIGIBILITY_SCHEMA = {
    "name": "check_insurance_eligibility",
    "description": "Check insurance eligibility and coverage for a patient. Returns coverage status and details.",
    "parameters": {
        "type": "object",
        "properties": {
            "patient_id": {
                "type": "string",
                "description": "Unique patient identifier"
            },
            "service_type": {
                "type": "string",
                "description": "Type of service to check coverage for (e.g., 'cardiology', 'general', 'specialist')"
            },
            "date_of_service": {
                "type": "string",
                "description": "Planned date of service in YYYY-MM-DD format"
            }
        },
        "required": ["patient_id"]
    }
}

# Available Slots Schema
AVAILABLE_SLOTS_SCHEMA = {
    "name": "find_available_slots",
    "description": "Find available appointment slots for a specific specialty or provider. Returns list of available time slots.",
    "parameters": {
        "type": "object",
        "properties": {
            "specialty": {
                "type": "string",
                "description": "Medical specialty (e.g., 'cardiology', 'dermatology', 'general practice')"
            },
            "provider_name": {
                "type": "string",
                "description": "Name of specific provider/doctor"
            },
            "date_from": {
                "type": "string",
                "description": "Start date for slot search in YYYY-MM-DD format"
            },
            "date_to": {
                "type": "string",
                "description": "End date for slot search in YYYY-MM-DD format"
            },
            "appointment_type": {
                "type": "string",
                "description": "Type of appointment (e.g., 'follow-up', 'new patient', 'consultation')"
            }
        },
        "required": ["specialty"]
    }
}

# Book Appointment Schema
BOOK_APPOINTMENT_SCHEMA = {
    "name": "book_appointment",
    "description": "Book an appointment for a patient. Returns confirmation details.",
    "parameters": {
        "type": "object",
        "properties": {
            "patient_id": {
                "type": "string",
                "description": "Unique patient identifier"
            },
            "slot_id": {
                "type": "string",
                "description": "ID of the available slot to book"
            },
            "appointment_type": {
                "type": "string",
                "description": "Type of appointment (e.g., 'follow-up', 'new patient', 'consultation')"
            },
            "reason": {
                "type": "string",
                "description": "Reason for the appointment"
            },
            "notes": {
                "type": "string",
                "description": "Additional notes for the appointment"
            }
        },
        "required": ["patient_id", "slot_id", "appointment_type"]
    }
}

# Cancel Appointment Schema
CANCEL_APPOINTMENT_SCHEMA = {
    "name": "cancel_appointment",
    "description": "Cancel an existing appointment. Returns cancellation confirmation.",
    "parameters": {
        "type": "object",
        "properties": {
            "appointment_id": {
                "type": "string",
                "description": "ID of the appointment to cancel"
            },
            "cancellation_reason": {
                "type": "string",
                "description": "Reason for cancellation"
            }
        },
        "required": ["appointment_id"]
    }
}

# Get Patient Appointments Schema
GET_APPOINTMENTS_SCHEMA = {
    "name": "get_patient_appointments",
    "description": "Get list of appointments for a patient. Returns upcoming and past appointments.",
    "parameters": {
        "type": "object",
        "properties": {
            "patient_id": {
                "type": "string",
                "description": "Unique patient identifier"
            },
            "status": {
                "type": "string",
                "description": "Filter by appointment status (e.g., 'upcoming', 'completed', 'cancelled', 'all')"
            }
        },
        "required": ["patient_id"]
    }
}

# All available tools
ALL_TOOL_SCHEMAS = [
    PATIENT_SEARCH_SCHEMA,
    INSURANCE_ELIGIBILITY_SCHEMA,
    AVAILABLE_SLOTS_SCHEMA,
    BOOK_APPOINTMENT_SCHEMA,
    CANCEL_APPOINTMENT_SCHEMA,
    GET_APPOINTMENTS_SCHEMA
]

def get_tools_for_llm():
    """Format tools for LLM function calling"""
    return [
        {
            "type": "function",
            "function": schema
        }
        for schema in ALL_TOOL_SCHEMAS
    ]
