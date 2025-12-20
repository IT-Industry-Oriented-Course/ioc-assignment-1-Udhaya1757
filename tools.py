"""
Mock Healthcare API Tools
These simulate real healthcare APIs for the POC.
In production, these would connect to actual FHIR servers or EHR systems.
"""
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import random

# Mock database for demonstration
MOCK_PATIENTS = {
    "P001": {
        "id": "P001",
        "name": "Ravi Kumar",
        "date_of_birth": "1985-03-15",
        "gender": "male",
        "contact": "+91-9876543210",
        "email": "ravi.kumar@email.com",
        "insurance_id": "INS-RK-001",
        "insurance_provider": "National Health Insurance"
    },
    "P002": {
        "id": "P002",
        "name": "Priya Sharma",
        "date_of_birth": "1990-07-22",
        "gender": "female",
        "contact": "+91-9876543211",
        "email": "priya.sharma@email.com",
        "insurance_id": "INS-PS-002",
        "insurance_provider": "Medicare Plus"
    },
    "P003": {
        "id": "P003",
        "name": "Amit Patel",
        "date_of_birth": "1978-11-08",
        "gender": "male",
        "contact": "+91-9876543212",
        "email": "amit.patel@email.com",
        "insurance_id": "INS-AP-003",
        "insurance_provider": "National Health Insurance"
    }
}

MOCK_PROVIDERS = {
    "cardiology": [
        {"id": "DR001", "name": "Dr. Sunita Verma", "specialty": "Cardiology"},
        {"id": "DR002", "name": "Dr. Rajesh Gupta", "specialty": "Cardiology"}
    ],
    "dermatology": [
        {"id": "DR003", "name": "Dr. Meera Singh", "specialty": "Dermatology"}
    ],
    "general practice": [
        {"id": "DR004", "name": "Dr. Anil Kumar", "specialty": "General Practice"},
        {"id": "DR005", "name": "Dr. Kavitha Reddy", "specialty": "General Practice"}
    ]
}

MOCK_APPOINTMENTS = {}

MOCK_INSURANCE_COVERAGE = {
    "National Health Insurance": {
        "cardiology": {"covered": True, "copay": 500, "deductible_remaining": 2000},
        "dermatology": {"covered": True, "copay": 300, "deductible_remaining": 2000},
        "general practice": {"covered": True, "copay": 100, "deductible_remaining": 2000}
    },
    "Medicare Plus": {
        "cardiology": {"covered": True, "copay": 750, "deductible_remaining": 1500},
        "dermatology": {"covered": False, "copay": 0, "deductible_remaining": 1500},
        "general practice": {"covered": True, "copay": 150, "deductible_remaining": 1500}
    }
}


def search_patient(
    patient_name: Optional[str] = None,
    patient_id: Optional[str] = None,
    date_of_birth: Optional[str] = None
) -> Dict[str, Any]:
    """
    Search for a patient by name, ID, or date of birth.
    Returns patient demographic information in FHIR-style format.
    """
    results = []
    
    for pid, patient in MOCK_PATIENTS.items():
        match = False
        
        if patient_id and patient_id.upper() == pid.upper():
            match = True
        elif patient_name and patient_name.lower() in patient["name"].lower():
            match = True
        elif date_of_birth and date_of_birth == patient["date_of_birth"]:
            match = True
        
        if match:
            results.append({
                "resourceType": "Patient",
                "id": patient["id"],
                "name": [{"text": patient["name"]}],
                "gender": patient["gender"],
                "birthDate": patient["date_of_birth"],
                "telecom": [
                    {"system": "phone", "value": patient["contact"]},
                    {"system": "email", "value": patient["email"]}
                ],
                "insurance": {
                    "id": patient["insurance_id"],
                    "provider": patient["insurance_provider"]
                }
            })
    
    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(results),
        "entry": results,
        "status": "success" if results else "no_results",
        "message": f"Found {len(results)} patient(s)" if results else "No patients found matching criteria"
    }


def check_insurance_eligibility(
    patient_id: str,
    service_type: Optional[str] = None,
    date_of_service: Optional[str] = None
) -> Dict[str, Any]:
    """
    Check insurance eligibility and coverage for a patient.
    Returns coverage status and details.
    """
    # Find patient
    patient = MOCK_PATIENTS.get(patient_id.upper())
    if not patient:
        return {
            "resourceType": "CoverageEligibilityResponse",
            "status": "error",
            "message": f"Patient {patient_id} not found"
        }
    
    insurance_provider = patient["insurance_provider"]
    coverage_info = MOCK_INSURANCE_COVERAGE.get(insurance_provider, {})
    
    if service_type:
        service_type_lower = service_type.lower()
        service_coverage = coverage_info.get(service_type_lower, {})
        
        return {
            "resourceType": "CoverageEligibilityResponse",
            "status": "active",
            "patient": {"id": patient_id, "name": patient["name"]},
            "insurance": {
                "id": patient["insurance_id"],
                "provider": insurance_provider
            },
            "service_type": service_type,
            "coverage": {
                "covered": service_coverage.get("covered", False),
                "copay": service_coverage.get("copay", 0),
                "deductible_remaining": service_coverage.get("deductible_remaining", 0)
            },
            "valid_until": (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d"),
            "message": "Eligibility verified successfully"
        }
    else:
        # Return all coverage
        return {
            "resourceType": "CoverageEligibilityResponse",
            "status": "active",
            "patient": {"id": patient_id, "name": patient["name"]},
            "insurance": {
                "id": patient["insurance_id"],
                "provider": insurance_provider
            },
            "all_coverage": coverage_info,
            "valid_until": (datetime.now() + timedelta(days=365)).strftime("%Y-%m-%d"),
            "message": "Eligibility verified successfully"
        }


def find_available_slots(
    specialty: str,
    provider_name: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    appointment_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Find available appointment slots for a specialty/provider.
    Returns list of available time slots.
    """
    specialty_lower = specialty.lower()
    providers = MOCK_PROVIDERS.get(specialty_lower, [])
    
    if not providers:
        return {
            "resourceType": "Bundle",
            "type": "searchset",
            "total": 0,
            "entry": [],
            "status": "error",
            "message": f"No providers found for specialty: {specialty}"
        }
    
    # Filter by provider name if specified
    if provider_name:
        providers = [p for p in providers if provider_name.lower() in p["name"].lower()]
    
    # Generate mock slots
    slots = []
    start_date = datetime.now() + timedelta(days=1)
    
    if date_from:
        try:
            start_date = datetime.strptime(date_from, "%Y-%m-%d")
        except ValueError:
            pass
    
    end_date = start_date + timedelta(days=7)
    if date_to:
        try:
            end_date = datetime.strptime(date_to, "%Y-%m-%d")
        except ValueError:
            pass
    
    slot_id_counter = 1
    current_date = start_date
    
    while current_date <= end_date:
        if current_date.weekday() < 5:  # Weekdays only
            for provider in providers:
                # Generate 2-3 random slots per provider per day
                for hour in [9, 11, 14, 16]:
                    if random.random() > 0.3:  # 70% chance slot is available
                        slot = {
                            "resourceType": "Slot",
                            "id": f"SLOT-{slot_id_counter:04d}",
                            "status": "free",
                            "start": current_date.replace(hour=hour, minute=0).isoformat(),
                            "end": current_date.replace(hour=hour, minute=30).isoformat(),
                            "provider": provider,
                            "specialty": specialty,
                            "appointment_type": appointment_type or "general"
                        }
                        slots.append(slot)
                        slot_id_counter += 1
        
        current_date += timedelta(days=1)
    
    # Limit to first 10 slots for readability
    slots = slots[:10]
    
    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(slots),
        "entry": slots,
        "status": "success",
        "message": f"Found {len(slots)} available slots for {specialty}"
    }


def book_appointment(
    patient_id: str,
    slot_id: str,
    appointment_type: str,
    reason: Optional[str] = None,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Book an appointment for a patient.
    Returns confirmation details.
    """
    # Validate patient exists
    patient = MOCK_PATIENTS.get(patient_id.upper())
    if not patient:
        return {
            "resourceType": "Appointment",
            "status": "error",
            "message": f"Patient {patient_id} not found"
        }
    
    # Generate appointment
    appointment_id = f"APT-{uuid.uuid4().hex[:8].upper()}"
    
    # Mock slot details (in real system, would validate slot exists and is available)
    appointment = {
        "resourceType": "Appointment",
        "id": appointment_id,
        "status": "booked",
        "appointmentType": appointment_type,
        "reason": reason or "Not specified",
        "description": notes,
        "start": (datetime.now() + timedelta(days=3)).isoformat(),
        "end": (datetime.now() + timedelta(days=3, minutes=30)).isoformat(),
        "participant": {
            "patient": {
                "id": patient["id"],
                "name": patient["name"]
            }
        },
        "slot_reference": slot_id,
        "created": datetime.now().isoformat(),
        "message": f"Appointment {appointment_id} successfully booked for {patient['name']}"
    }
    
    # Store appointment
    MOCK_APPOINTMENTS[appointment_id] = appointment
    
    return appointment


def cancel_appointment(
    appointment_id: str,
    cancellation_reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    Cancel an existing appointment.
    Returns cancellation confirmation.
    """
    if appointment_id in MOCK_APPOINTMENTS:
        MOCK_APPOINTMENTS[appointment_id]["status"] = "cancelled"
        MOCK_APPOINTMENTS[appointment_id]["cancellation_reason"] = cancellation_reason
        
        return {
            "resourceType": "Appointment",
            "id": appointment_id,
            "status": "cancelled",
            "cancellation_reason": cancellation_reason or "Not specified",
            "cancelled_at": datetime.now().isoformat(),
            "message": f"Appointment {appointment_id} successfully cancelled"
        }
    else:
        return {
            "resourceType": "Appointment",
            "status": "error",
            "message": f"Appointment {appointment_id} not found"
        }


def get_patient_appointments(
    patient_id: str,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get list of appointments for a patient.
    Returns upcoming and past appointments.
    """
    patient = MOCK_PATIENTS.get(patient_id.upper())
    if not patient:
        return {
            "resourceType": "Bundle",
            "type": "searchset",
            "total": 0,
            "entry": [],
            "status": "error",
            "message": f"Patient {patient_id} not found"
        }
    
    # Filter appointments by patient
    patient_appointments = [
        apt for apt in MOCK_APPOINTMENTS.values()
        if apt.get("participant", {}).get("patient", {}).get("id") == patient_id.upper()
    ]
    
    # Filter by status if specified
    if status and status != "all":
        patient_appointments = [
            apt for apt in patient_appointments
            if apt.get("status") == status
        ]
    
    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": len(patient_appointments),
        "entry": patient_appointments,
        "status": "success",
        "message": f"Found {len(patient_appointments)} appointment(s) for patient {patient['name']}"
    }


# Tool execution mapping
TOOL_FUNCTIONS = {
    "search_patient": search_patient,
    "check_insurance_eligibility": check_insurance_eligibility,
    "find_available_slots": find_available_slots,
    "book_appointment": book_appointment,
    "cancel_appointment": cancel_appointment,
    "get_patient_appointments": get_patient_appointments
}


def execute_tool(tool_name: str, arguments: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
    """
    Execute a tool function with the given arguments.
    If dry_run is True, returns what would be executed without actually executing.
    """
    if tool_name not in TOOL_FUNCTIONS:
        return {
            "status": "error",
            "message": f"Unknown tool: {tool_name}"
        }
    
    if dry_run:
        return {
            "status": "dry_run",
            "tool": tool_name,
            "arguments": arguments,
            "message": f"DRY RUN: Would execute {tool_name} with arguments: {arguments}"
        }
    
    try:
        result = TOOL_FUNCTIONS[tool_name](**arguments)
        return result
    except Exception as e:
        return {
            "status": "error",
            "tool": tool_name,
            "message": f"Error executing {tool_name}: {str(e)}"
        }
