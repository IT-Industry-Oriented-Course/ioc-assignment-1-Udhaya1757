"""
Configuration for the Clinical Workflow Agent
"""
import os

# Hugging Face API Configuration
# IMPORTANT: Do NOT hard-code API keys in source. Set HF_API_KEY in your environment.
HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = os.getenv("HF_MODEL", "mistralai/Mistral-7B-Instruct-v0.3")  # Model to use

# Agent Configuration
DRY_RUN_MODE = False  # Set to True to simulate API calls without executing
DEFAULT_DRY_RUN_DEMO = False  # Demo mode dry run setting
LOG_FILE = "audit_log.json"

# Safety Configuration
BLOCKED_INTENTS = [
    "diagnosis",
    "medical_advice", 
    "prescription",
    "treatment_recommendation",
    "symptom_analysis"
]

SAFETY_DISCLAIMER = """
I am a clinical workflow orchestrator agent. I can help with:
- Scheduling appointments
- Checking insurance eligibility
- Finding available time slots
- Managing patient appointments

I CANNOT provide:
- Medical diagnoses
- Treatment recommendations
- Medical advice
- Prescription information

If you need medical assistance, please consult a healthcare professional.
"""
