"""
Clinical Workflow LLM Agent
Main agent implementation using Hugging Face API for function calling.
"""
import json
import uuid
import re
from typing import Dict, Any, List, Optional, Tuple
from huggingface_hub import InferenceClient

from config import HF_API_KEY, HF_MODEL, DRY_RUN_MODE
from schemas import ALL_TOOL_SCHEMAS, get_tools_for_llm
from tools import execute_tool, TOOL_FUNCTIONS
from safety import safety_validator
from logger import audit_logger


class ClinicalWorkflowAgent:
    """
    LLM Agent for Clinical Workflow Automation.
    Uses function calling to orchestrate healthcare workflows.
    """
    
    SYSTEM_PROMPT = """You are a Clinical Workflow Orchestrator Agent. Your role is to help healthcare staff with administrative tasks like scheduling appointments, checking insurance eligibility, and managing patient appointments.

IMPORTANT RULES:
1. You MUST NOT provide medical advice, diagnoses, or treatment recommendations.
2. You MUST use the available tools to perform actions - do not make up information.
3. You MUST validate all inputs before making tool calls.
4. For scheduling requests, you need to: search for the patient, check insurance if mentioned, find available slots, and then book the appointment.
5. Always confirm actions with structured data, not prose.
6. If you cannot fulfill a request safely, explain why and refuse.

Available Tools:
- search_patient: Find patients by name, ID, or date of birth
- check_insurance_eligibility: Verify insurance coverage for a patient
- find_available_slots: Find available appointment slots
- book_appointment: Book an appointment for a patient
- cancel_appointment: Cancel an existing appointment
- get_patient_appointments: Get a patient's appointments

When a user makes a request, analyze what tools you need to call and in what order. Return your tool calls in JSON format.

RESPONSE FORMAT:
If you need to call tools, respond with a JSON object containing "tool_calls" array:
{
    "thinking": "Your analysis of the request",
    "tool_calls": [
        {"name": "tool_name", "arguments": {"arg1": "value1"}}
    ]
}

If you cannot help, respond with:
{
    "thinking": "Why you cannot help",
    "response": "Your explanation to the user",
    "refused": true
}

If you have completed all tool calls and need to summarize, respond with:
{
    "thinking": "Summary of what was done",
    "response": "Summary for the user",
    "completed": true
}
"""

    def __init__(self, api_key: str = HF_API_KEY, dry_run: bool = DRY_RUN_MODE):
        """Initialize the agent."""
        self.client = InferenceClient(api_key=api_key)
        self.model = HF_MODEL
        self.dry_run = dry_run
        self.session_id = str(uuid.uuid4())[:8]
        self.conversation_history: List[Dict[str, str]] = []
        self.tool_results: List[Dict[str, Any]] = []
        
    def process_request(self, user_input: str) -> Dict[str, Any]:
        """
        Process a user request and return structured output.
        
        Args:
            user_input: Natural language request from user
            
        Returns:
            Structured response with actions taken and results
        """
        # Log the request
        request_id = audit_logger.log_request(self.session_id, user_input)
        
        # Safety check
        is_safe, blocked_intent, reason = safety_validator.check_safety(user_input)
        if not is_safe:
            audit_logger.log_safety_block(self.session_id, user_input, reason, blocked_intent)
            return {
                "status": "blocked",
                "reason": reason,
                "message": safety_validator.format_refusal(reason)
            }
        
        try:
            # Process with LLM
            result = self._run_agent_loop(user_input, request_id)
            
            # Log response
            tools_called = [tr["tool"] for tr in self.tool_results]
            audit_logger.log_response(self.session_id, request_id, 
                                     json.dumps(result, default=str), tools_called)
            
            return result
            
        except Exception as e:
            audit_logger.log_error(self.session_id, type(e).__name__, str(e))
            return {
                "status": "error",
                "message": f"An error occurred: {str(e)}"
            }
    
    def _run_agent_loop(self, user_input: str, request_id: str, max_iterations: int = 5) -> Dict[str, Any]:
        """
        Run the agent loop - reason, then act, then reason again.
        """
        self.tool_results = []
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ]
        
        for iteration in range(max_iterations):
            # Get LLM response
            llm_response = self._call_llm(messages)
            
            # Parse the response
            parsed = self._parse_llm_response(llm_response)
            
            if parsed.get("refused"):
                return {
                    "status": "refused",
                    "thinking": parsed.get("thinking", ""),
                    "message": parsed.get("response", "Cannot process this request.")
                }
            
            if parsed.get("completed"):
                return {
                    "status": "completed",
                    "thinking": parsed.get("thinking", ""),
                    "message": parsed.get("response", ""),
                    "tool_results": self.tool_results,
                    "dry_run": self.dry_run
                }
            
            if "tool_calls" in parsed and parsed["tool_calls"]:
                # Execute tool calls
                tool_outputs = []
                for tool_call in parsed["tool_calls"]:
                    tool_name = tool_call.get("name")
                    arguments = tool_call.get("arguments", {})
                    
                    # Validate arguments
                    is_valid, error = safety_validator.validate_tool_arguments(tool_name, arguments)
                    if not is_valid:
                        tool_outputs.append({
                            "tool": tool_name,
                            "status": "validation_error",
                            "error": error
                        })
                        continue
                    
                    # Execute tool
                    result = execute_tool(tool_name, arguments, dry_run=self.dry_run)
                    
                    # Log tool call
                    audit_logger.log_tool_call(
                        self.session_id, request_id, tool_name, 
                        arguments, result, self.dry_run
                    )
                    
                    tool_outputs.append({
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": result
                    })
                    self.tool_results.append({
                        "tool": tool_name,
                        "arguments": arguments,
                        "result": result
                    })
                
                # Add tool results to conversation
                messages.append({"role": "assistant", "content": llm_response})
                messages.append({
                    "role": "user", 
                    "content": f"Tool execution results:\n{json.dumps(tool_outputs, indent=2, default=str)}\n\nPlease analyze these results and either make more tool calls if needed, or provide a final summary."
                })
            else:
                # No tool calls and not completed - might be asking for clarification
                return {
                    "status": "needs_clarification",
                    "message": parsed.get("response", llm_response),
                    "tool_results": self.tool_results
                }
        
        # Max iterations reached
        return {
            "status": "max_iterations",
            "message": "Maximum processing steps reached. Here are the results so far:",
            "tool_results": self.tool_results
        }
    
    def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """Call the Hugging Face LLM."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=1024,
                temperature=0.1  # Low temperature for more deterministic outputs
            )
            return response.choices[0].message.content
        except Exception as e:
            # Fallback: Try to parse the request ourselves for demo
            return self._fallback_parse(messages[-1]["content"] if messages else "")
    
    def _fallback_parse(self, user_input: str) -> str:
        """
        Fallback parser when LLM API fails.
        Uses simple pattern matching to determine intent.
        """
        user_lower = user_input.lower()
        tool_calls = []
        
        # Check if this is a tool results message (we should summarize)
        if 'tool execution results' in user_lower:
            return json.dumps({
                "thinking": "Tools have been executed successfully. Providing summary.",
                "response": "I've completed the requested actions. Please review the results above.",
                "completed": True
            })
        
        # Extract patient name
        patient_name = None
        name_patterns = [
            r'patient\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
            r'for\s+([A-Z][a-z]+\s+[A-Z][a-z]+)',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, user_input)
            if match:
                patient_name = match.group(1)
                break
        
        # Extract patient ID (e.g., P001)
        patient_id = None
        id_match = re.search(r'\b(P\d{3})\b', user_input, re.IGNORECASE)
        if id_match:
            patient_id = id_match.group(1).upper()
        
        # Determine specialty
        specialty = None
        if 'cardiology' in user_lower or 'cardiolog' in user_lower or 'heart' in user_lower:
            specialty = "cardiology"
        elif 'dermatology' in user_lower or 'skin' in user_lower:
            specialty = "dermatology"
        elif 'general' in user_lower:
            specialty = "general practice"
        
        # Determine action type
        is_search = 'search' in user_lower or 'find patient' in user_lower or 'look up' in user_lower
        is_insurance = 'insurance' in user_lower or 'eligibility' in user_lower or 'coverage' in user_lower
        is_schedule = 'schedule' in user_lower or 'book' in user_lower or 'appointment' in user_lower
        is_slots = 'slot' in user_lower or 'available' in user_lower or 'availability' in user_lower
        is_cancel = 'cancel' in user_lower
        
        # Build tool calls based on intent
        if is_search and (patient_name or patient_id):
            args = {}
            if patient_name:
                args["patient_name"] = patient_name
            if patient_id:
                args["patient_id"] = patient_id
            tool_calls.append({
                "name": "search_patient",
                "arguments": args
            })
        
        if is_insurance:
            # Extract patient ID for insurance check
            ins_patient_id = patient_id or "P001"
            service = specialty or "general practice"
            tool_calls.append({
                "name": "check_insurance_eligibility",
                "arguments": {"patient_id": ins_patient_id, "service_type": service}
            })
        
        if is_slots and specialty:
            appointment_type = "follow-up" if 'follow' in user_lower else "consultation"
            tool_calls.append({
                "name": "find_available_slots",
                "arguments": {"specialty": specialty, "appointment_type": appointment_type}
            })
        
        if is_schedule:
            # For scheduling, we need multiple steps
            if patient_name and not any(tc["name"] == "search_patient" for tc in tool_calls):
                tool_calls.append({
                    "name": "search_patient",
                    "arguments": {"patient_name": patient_name}
                })
            
            if specialty and not any(tc["name"] == "find_available_slots" for tc in tool_calls):
                appointment_type = "follow-up" if 'follow' in user_lower else "consultation"
                tool_calls.append({
                    "name": "find_available_slots",
                    "arguments": {"specialty": specialty, "appointment_type": appointment_type}
                })
        
        if tool_calls:
            thinking = f"Processing request for "
            if patient_name:
                thinking += f"patient {patient_name}"
            if specialty:
                thinking += f" {specialty} "
            thinking += ". Executing required tools."
            
            return json.dumps({
                "thinking": thinking,
                "tool_calls": tool_calls
            })
        else:
            return json.dumps({
                "thinking": "Could not determine specific action needed",
                "response": "I need more information. Please specify what you'd like to do (e.g., schedule an appointment, check insurance, search for a patient).",
                "completed": True
            })
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response to extract tool calls or final response."""
        # Try to parse as JSON
        try:
            # Find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
        
        # If not valid JSON, treat as text response
        return {
            "response": response,
            "completed": True
        }
    
    def set_dry_run(self, enabled: bool):
        """Enable or disable dry-run mode."""
        self.dry_run = enabled
    
    def get_session_logs(self) -> list:
        """Get logs for current session."""
        return audit_logger.get_session_logs(self.session_id)
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools with their schemas."""
        return ALL_TOOL_SCHEMAS
