# Clinical Workflow Automation Agent

A function-calling LLM agent for clinical workflow automation that interprets natural-language clinical or operational requests and safely interacts with external healthcare APIs.

## 🏥 Overview

This agent acts as an **intelligent coordinator** for healthcare administrative tasks, NOT a medical advice oracle. It uses function calling to orchestrate workflows like:

- Patient search and lookup
- Insurance eligibility verification
- Appointment scheduling
- Appointment management (view, cancel)

## ⚠️ Safety First

The agent **CANNOT and WILL NOT**:
- Provide medical diagnoses
- Give treatment recommendations
- Offer medical advice
- Generate prescriptions
- Produce hallucinated patient data

If asked for medical advice, the agent will refuse with justification.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd clinical_agent
pip install -r requirements.txt
```

### 2. Set API Key (Required)

You **must** set your Hugging Face API key in your environment before running the agent:

```bash
# Windows PowerShell
$env:HF_API_KEY = "your_hf_api_key_here"

# Windows Command Prompt
set HF_API_KEY=your_hf_api_key_here

# Linux/Mac
export HF_API_KEY=your_hf_api_key_here
```

To make it permanent on Windows:
```powershell
[Environment]::SetEnvironmentVariable("HF_API_KEY", "your_hf_api_key_here", "User")
```

Get your API key from [Hugging Face](https://huggingface.co/settings/tokens)

### 3. Run the Agent

**Interactive Mode:**
```bash
python main.py
```

**Demo Mode:**
```bash
python main.py --demo
```

## 📋 Available Commands

| Command | Description |
|---------|-------------|
| `help` | Show available commands |
| `tools` | List all available tools with schemas |
| `dry-run on` | Enable dry-run mode (simulate without executing) |
| `dry-run off` | Disable dry-run mode |
| `logs` | Show session audit logs |
| `disclaimer` | Show safety disclaimer |
| `clear` | Clear the screen |
| `quit` | Exit the application |

## 🔧 Available Tools

### 1. `search_patient`
Search for patients by name, ID, or date of birth.

### 2. `check_insurance_eligibility`
Verify insurance coverage and eligibility for a patient.

### 3. `find_available_slots`
Find available appointment slots for a specialty/provider.

### 4. `book_appointment`
Book an appointment for a patient.

### 5. `cancel_appointment`
Cancel an existing appointment.

### 6. `get_patient_appointments`
Get list of appointments for a patient.

## 💡 Example Requests

```
"Search for patient Ravi Kumar"
"Check insurance eligibility for patient P001 for cardiology"
"Schedule a cardiology follow-up for patient Ravi Kumar next week"
"Find available dermatology slots"
"Cancel appointment APT-12345678"
"Show appointments for patient P002"
```

## 🏗️ Architecture

```
clinical_agent/
├── agent.py        # Main LLM agent with function calling
├── config.py       # Configuration settings (env-based)
├── logger.py       # Audit logging for compliance
├── main.py         # CLI application entry point
├── safety.py       # Safety validation and guards
├── schemas.py      # FHIR-style JSON schemas for tools
├── tools.py        # Mock healthcare API implementations
├── .gitignore      # Git ignore patterns
└── requirements.txt
```

## 📝 Audit Logging

All actions are logged for compliance in `audit_log.json`:

- Request logs (user inputs)
- Tool execution logs (function calls with arguments)
- Response logs (agent outputs)
- Safety blocks (refused requests)
- Error logs

## 🧪 Dry-Run Mode

Enable dry-run mode to simulate actions without executing:

```
dry-run on
```

In dry-run mode:
- All tool calls are logged
- No actual changes are made
- You can preview what would happen

## 🔒 Security & Compliance

- All actions are logged with timestamps
- Safety checks prevent medical advice
- Input validation on all tool calls
- Structured outputs (no hallucinated data)
- Session tracking for audit trails

## 📊 Mock Data

The POC includes mock data for demonstration:

**Patients:**
- P001: Ravi Kumar
- P002: Priya Sharma
- P003: Amit Patel

**Specialties:**
- Cardiology
- Dermatology
- General Practice

**Insurance Providers:**
- National Health Insurance
- Medicare Plus

## 🎯 Technology Stack

- **LLM**: Hugging Face (Mistral-7B-Instruct-v0.3)
- **Function Calling**: JSON-based tool schemas
- **Validation**: FHIR-style object schemas
- **Logging**: JSON audit logs

## 📚 References

- [Hugging Face Inference API](https://huggingface.co/docs/huggingface_hub/guides/inference)
- [FHIR Resources](https://www.hl7.org/fhir/resourcelist.html)
- [LangChain Tools](https://python.langchain.com/docs/modules/agents/tools/)

## � Setup & Reproduction

### Clone the Repository
```bash
git clone https://github.com/IT-Industry-Oriented-Course/ioc-assignment-1-Udhaya1757.git
cd ioc-assignment-1-Udhaya1757
```

### Create Virtual Environment & Install Dependencies
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Set Hugging Face API Key
```bash
# Windows PowerShell
$env:HF_API_KEY = "your_hf_api_key_here"

# Linux/Mac
export HF_API_KEY="your_hf_api_key_here"
```

### Run the Agent
```bash
# Demo mode (simulates workflow with mock data)
python main.py --demo

# Interactive mode (type requests live)
python main.py
```

## 🔐 Security Notes

- **No hardcoded secrets**: API keys must be set via environment variables
- **All actions logged**: Audit trail in `audit_log.json` for compliance
- **Safety validated**: Input validation and medical advice blocking
- **Mock data only**: POC uses mock healthcare data; connect to real APIs in production

## �👨‍💻 Author

Clinical Workflow Automation Agent - POC Implementation
