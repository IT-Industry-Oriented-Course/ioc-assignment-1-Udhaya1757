"""
Safety and Validation Module for Clinical Workflow Agent
Implements safety guards to prevent medical advice and ensure proper input validation.
"""
import re
from typing import Tuple, Optional, Dict, Any
from config import BLOCKED_INTENTS, SAFETY_DISCLAIMER


class SafetyValidator:
    """Validates requests and prevents unsafe operations."""
    
    # Patterns that indicate medical advice requests
    MEDICAL_ADVICE_PATTERNS = [
        r'\b(diagnos|symptom|treatment|prescri|medic|cure|disease|illness|sick)\w*\b',
        r'\bwhat\s+(is|are|does|should)\s+.*(disease|condition|symptom|treatment)\b',
        r'\bhow\s+to\s+(treat|cure|heal|fix)\b',
        r'\bshould\s+i\s+take\b',
        r'\bis\s+it\s+(safe|dangerous|harmful)\b',
        r'\bwhat\s+medication\b',
        r'\bside\s+effect\b',
        r'\bdosage\b',
    ]
    
    # Patterns for valid workflow requests
    VALID_WORKFLOW_PATTERNS = [
        r'\b(schedul|book|appointment|slot)\w*\b',
        r'\b(insurance|eligibility|coverage)\b',
        r'\b(patient|find|search)\b',
        r'\b(cancel|reschedul)\w*\b',
        r'\b(follow.?up|consultation|visit)\b',
        r'\b(available|availability)\b',
    ]
    
    def __init__(self):
        self.medical_patterns = [re.compile(p, re.IGNORECASE) for p in self.MEDICAL_ADVICE_PATTERNS]
        self.workflow_patterns = [re.compile(p, re.IGNORECASE) for p in self.VALID_WORKFLOW_PATTERNS]
    
    def check_safety(self, user_input: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Check if the user input is safe to process.
        
        Returns:
            Tuple of (is_safe, blocked_intent, reason)
        """
        # Check for medical advice patterns
        for pattern in self.medical_patterns:
            if pattern.search(user_input):
                # But allow if it also contains workflow patterns
                has_workflow = any(wp.search(user_input) for wp in self.workflow_patterns)
                if not has_workflow:
                    return (False, "medical_advice", 
                            "This appears to be a request for medical advice. I can only help with scheduling and administrative tasks.")
        
        # Check for explicit blocked intents
        lower_input = user_input.lower()
        
        if any(intent in lower_input for intent in ['diagnose', 'diagnosis']):
            if 'appointment' not in lower_input and 'schedule' not in lower_input:
                return (False, "diagnosis", 
                        "I cannot provide diagnoses. Please consult a healthcare professional.")
        
        if 'prescribe' in lower_input or 'prescription' in lower_input:
            if 'appointment' not in lower_input and 'refill' not in lower_input:
                return (False, "prescription",
                        "I cannot provide prescriptions. Please contact your healthcare provider.")
        
        return (True, None, None)
    
    def validate_tool_arguments(self, tool_name: str, arguments: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Validate arguments for a tool call.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if tool_name == "search_patient":
            # At least one search parameter required
            if not any([arguments.get("patient_name"), 
                       arguments.get("patient_id"), 
                       arguments.get("date_of_birth")]):
                return (False, "At least one search parameter (patient_name, patient_id, or date_of_birth) is required")
        
        elif tool_name == "check_insurance_eligibility":
            if not arguments.get("patient_id"):
                return (False, "patient_id is required for insurance eligibility check")
        
        elif tool_name == "find_available_slots":
            if not arguments.get("specialty"):
                return (False, "specialty is required to find available slots")
        
        elif tool_name == "book_appointment":
            required = ["patient_id", "slot_id", "appointment_type"]
            missing = [r for r in required if not arguments.get(r)]
            if missing:
                return (False, f"Missing required fields: {', '.join(missing)}")
        
        elif tool_name == "cancel_appointment":
            if not arguments.get("appointment_id"):
                return (False, "appointment_id is required to cancel an appointment")
        
        elif tool_name == "get_patient_appointments":
            if not arguments.get("patient_id"):
                return (False, "patient_id is required to get appointments")
        
        # Validate date formats if present
        date_fields = ["date_of_birth", "date_of_service", "date_from", "date_to"]
        for field in date_fields:
            if field in arguments and arguments[field]:
                if not self._is_valid_date(arguments[field]):
                    return (False, f"Invalid date format for {field}. Use YYYY-MM-DD format.")
        
        return (True, None)
    
    def _is_valid_date(self, date_str: str) -> bool:
        """Check if a string is a valid YYYY-MM-DD date."""
        import re
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(pattern, date_str):
            return False
        
        try:
            from datetime import datetime
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def get_safety_disclaimer(self) -> str:
        """Return the safety disclaimer."""
        return SAFETY_DISCLAIMER
    
    def format_refusal(self, reason: str) -> str:
        """Format a refusal message."""
        return f"""
⚠️ **Request Declined**

{reason}

{SAFETY_DISCLAIMER}
"""


# Global validator instance
safety_validator = SafetyValidator()
