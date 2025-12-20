"""
Audit Logger for Clinical Workflow Agent
Logs all actions for compliance and auditability.
"""
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from config import LOG_FILE


class AuditLogger:
    """Handles logging of all agent actions for compliance."""
    
    def __init__(self, log_file: str = LOG_FILE):
        self.log_file = log_file
        self._ensure_log_file()
    
    def _ensure_log_file(self):
        """Ensure log file exists."""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                json.dump([], f)
    
    def _read_logs(self) -> list:
        """Read existing logs."""
        try:
            with open(self.log_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _write_logs(self, logs: list):
        """Write logs to file."""
        with open(self.log_file, 'w') as f:
            json.dump(logs, f, indent=2, default=str)
    
    def log_request(self, 
                    session_id: str,
                    user_input: str,
                    timestamp: Optional[datetime] = None) -> str:
        """Log incoming user request."""
        logs = self._read_logs()
        
        entry = {
            "id": f"REQ-{len(logs)+1:06d}",
            "type": "request",
            "session_id": session_id,
            "timestamp": (timestamp or datetime.now()).isoformat(),
            "user_input": user_input
        }
        
        logs.append(entry)
        self._write_logs(logs)
        
        return entry["id"]
    
    def log_safety_block(self,
                         session_id: str,
                         user_input: str,
                         reason: str,
                         blocked_intent: str):
        """Log when a request is blocked for safety reasons."""
        logs = self._read_logs()
        
        entry = {
            "id": f"BLOCK-{len(logs)+1:06d}",
            "type": "safety_block",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "reason": reason,
            "blocked_intent": blocked_intent
        }
        
        logs.append(entry)
        self._write_logs(logs)
    
    def log_tool_call(self,
                      session_id: str,
                      request_id: str,
                      tool_name: str,
                      arguments: Dict[str, Any],
                      result: Dict[str, Any],
                      dry_run: bool = False):
        """Log a tool/function call."""
        logs = self._read_logs()
        
        entry = {
            "id": f"TOOL-{len(logs)+1:06d}",
            "type": "tool_call",
            "session_id": session_id,
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
            "tool_name": tool_name,
            "arguments": arguments,
            "result_status": result.get("status", "unknown"),
            "result_summary": self._summarize_result(result),
            "dry_run": dry_run
        }
        
        logs.append(entry)
        self._write_logs(logs)
        
        return entry["id"]
    
    def log_response(self,
                     session_id: str,
                     request_id: str,
                     response: str,
                     tools_called: list):
        """Log agent response."""
        logs = self._read_logs()
        
        entry = {
            "id": f"RESP-{len(logs)+1:06d}",
            "type": "response",
            "session_id": session_id,
            "request_id": request_id,
            "timestamp": datetime.now().isoformat(),
            "response_summary": response[:500] if len(response) > 500 else response,
            "tools_called": tools_called
        }
        
        logs.append(entry)
        self._write_logs(logs)
    
    def log_error(self,
                  session_id: str,
                  error_type: str,
                  error_message: str,
                  context: Optional[Dict[str, Any]] = None):
        """Log an error."""
        logs = self._read_logs()
        
        entry = {
            "id": f"ERR-{len(logs)+1:06d}",
            "type": "error",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "error_type": error_type,
            "error_message": error_message,
            "context": context
        }
        
        logs.append(entry)
        self._write_logs(logs)
    
    def _summarize_result(self, result: Dict[str, Any]) -> str:
        """Create a brief summary of the result."""
        if "message" in result:
            return result["message"]
        elif "status" in result:
            return f"Status: {result['status']}"
        else:
            return "Completed"
    
    def get_session_logs(self, session_id: str) -> list:
        """Get all logs for a specific session."""
        logs = self._read_logs()
        return [log for log in logs if log.get("session_id") == session_id]
    
    def get_recent_logs(self, count: int = 50) -> list:
        """Get most recent log entries."""
        logs = self._read_logs()
        return logs[-count:]


# Global logger instance
audit_logger = AuditLogger()
