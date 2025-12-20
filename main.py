"""
Clinical Workflow Agent - Main Application Entry Point
Interactive CLI for demonstrating the agent capabilities.
"""
import json
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import ClinicalWorkflowAgent
from config import DRY_RUN_MODE, SAFETY_DISCLAIMER


def print_banner():
    """Print application banner."""
    print("\n" + "="*70)
    print("🏥 CLINICAL WORKFLOW AUTOMATION AGENT")
    print("="*70)
    print("""
This agent helps with clinical administrative tasks:
• Schedule appointments
• Check insurance eligibility
• Search for patients
• Manage appointments

Type 'help' for commands, 'quit' to exit.
""")
    print("="*70 + "\n")


def print_help():
    """Print help information."""
    print("""
📋 AVAILABLE COMMANDS:
  help          - Show this help message
  tools         - List available tools/functions
  dry-run on    - Enable dry-run mode (simulate without executing)
  dry-run off   - Disable dry-run mode
  logs          - Show session logs
  disclaimer    - Show safety disclaimer
  clear         - Clear screen
  quit/exit     - Exit the application

💡 EXAMPLE REQUESTS:
  "Search for patient Ravi Kumar"
  "Check insurance eligibility for patient P001 for cardiology"
  "Schedule a cardiology follow-up for patient Ravi Kumar next week"
  "Find available cardiology slots for next week"
  "Cancel appointment APT-12345678"
""")


def print_tools(agent: ClinicalWorkflowAgent):
    """Print available tools."""
    print("\n🔧 AVAILABLE TOOLS:\n")
    for tool in agent.get_available_tools():
        print(f"  📌 {tool['name']}")
        print(f"     {tool['description']}")
        if tool.get('parameters', {}).get('properties'):
            print("     Parameters:")
            for param, details in tool['parameters']['properties'].items():
                required = "required" if param in tool['parameters'].get('required', []) else "optional"
                print(f"       - {param} ({required}): {details.get('description', 'N/A')}")
        print()


def format_result(result: dict) -> str:
    """Format agent result for display with complete JSON output."""
    output = []
    
    status = result.get("status", "unknown")
    
    if status == "blocked":
        output.append("🚫 REQUEST BLOCKED")
        output.append(result.get("message", ""))
        
    elif status == "refused":
        output.append("⚠️ REQUEST REFUSED")
        if result.get("thinking"):
            output.append(f"Reasoning: {result['thinking']}")
        output.append(result.get("message", ""))
        
    elif status == "completed":
        output.append("✅ REQUEST COMPLETED")
        if result.get("dry_run"):
            output.append("   [DRY-RUN MODE - No actual changes made]")
        if result.get("thinking"):
            output.append(f"\n📝 Analysis: {result['thinking']}")
        if result.get("message"):
            output.append(f"\n💬 Summary: {result['message']}")
        
        if result.get("tool_results"):
            output.append("\n" + "="*60)
            output.append("📊 DETAILED FUNCTION CALL RESULTS")
            output.append("="*60)
            
            for i, tr in enumerate(result["tool_results"], 1):
                output.append(f"\n{'─'*60}")
                output.append(f"🔧 FUNCTION CALL #{i}")
                output.append(f"{'─'*60}")
                output.append(f"\n📌 Function Name: {tr['tool']}")
                output.append(f"\n📥 INPUT ARGUMENTS:")
                output.append(json.dumps(tr.get('arguments', {}), indent=4, default=str))
                
                output.append(f"\n📤 OUTPUT (Complete JSON Response):")
                tool_result = tr.get('result', {})
                output.append(json.dumps(tool_result, indent=4, default=str))
                        
    elif status == "needs_clarification":
        output.append("❓ NEED MORE INFORMATION")
        output.append(result.get("message", ""))
        
    elif status == "error":
        output.append("❌ ERROR")
        output.append(result.get("message", "An error occurred"))
        
    else:
        output.append(f"Status: {status}")
        output.append(json.dumps(result, indent=2, default=str))
    
    return "\n".join(output)


def run_interactive():
    """Run the interactive CLI."""
    print_banner()
    
    # Initialize agent
    agent = ClinicalWorkflowAgent(dry_run=DRY_RUN_MODE)
    print(f"Session ID: {agent.session_id}")
    print(f"Dry-Run Mode: {'ON' if agent.dry_run else 'OFF'}\n")
    
    while True:
        try:
            user_input = input("🩺 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == 'quit' or user_input.lower() == 'exit':
                print("\n👋 Goodbye! Stay healthy!\n")
                break
                
            elif user_input.lower() == 'help':
                print_help()
                continue
                
            elif user_input.lower() == 'tools':
                print_tools(agent)
                continue
                
            elif user_input.lower() == 'dry-run on':
                agent.set_dry_run(True)
                print("✅ Dry-run mode ENABLED - Actions will be simulated\n")
                continue
                
            elif user_input.lower() == 'dry-run off':
                agent.set_dry_run(False)
                print("✅ Dry-run mode DISABLED - Actions will be executed\n")
                continue
                
            elif user_input.lower() == 'logs':
                logs = agent.get_session_logs()
                print("\n📋 SESSION LOGS:")
                print(json.dumps(logs[-10:], indent=2, default=str))
                print()
                continue
                
            elif user_input.lower() == 'disclaimer':
                print(SAFETY_DISCLAIMER)
                continue
                
            elif user_input.lower() == 'clear':
                os.system('cls' if os.name == 'nt' else 'clear')
                print_banner()
                continue
            
            # Process the request
            print("\n🔄 Processing...\n")
            result = agent.process_request(user_input)
            
            # Display result
            print("\n" + "─"*50)
            print(format_result(result))
            print("─"*50 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}\n")


def run_demo():
    """Run a demonstration of the agent."""
    print_banner()
    print("🎬 RUNNING DEMO MODE (Actual execution - not dry-run)\n")
    
    agent = ClinicalWorkflowAgent(dry_run=False)  # Actual execution to show mock data
    
    demo_requests = [
        "Search for patient Ravi Kumar",
        "Check insurance eligibility for patient P001 for cardiology",
        "Find available cardiology slots for next week",
        "Schedule a cardiology follow-up for patient Ravi Kumar"
    ]
    
    for request in demo_requests:
        print(f"\n{'='*60}")
        print(f"📝 Request: {request}")
        print('='*60)
        
        result = agent.process_request(request)
        print(format_result(result))
        print()
    
    print("\n✅ Demo completed!\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        run_demo()
    else:
        run_interactive()
