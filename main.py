"""
Optimization Copilot - Main Entry Point

A general-purpose AI agent system that transforms any business optimization 
problem into a solved mathematical model.
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

from config import settings
from utils.logger import get_logger, get_session_logger
from utils.exceptions import OptimizationCopilotError, ConfigurationError
from memory.state_manager import ProjectState
from memory.conversation_tracker import ConversationTracker
from agents.orchestrator import OrchestratorAgent
from agents.intake_agent import IntakeAgent
from agents.clarification_agent import ClarificationAgent
from agents.data_engineer_agent import DataEngineerAgent
from agents.model_selector_agent import ModelSelectorAgent
from agents.formulation_agent import FormulationAgent
from agents.solver_agent import SolverAgent
from tools.file_handler import FileHandler


logger = get_logger(__name__)


class OptimizationCopilot:
    """
    Main copilot orchestrator for business optimization problems.
    """
    
    def __init__(self, session_id: Optional[str] = None):
        """
        Initialize the copilot.
        
        Args:
            session_id: Optional session ID (creates new if not provided)
        """
        # Validate configuration
        try:
            settings.validate()
            settings.create_workspace_dirs()
        except Exception as e:
            raise ConfigurationError(f"Configuration error: {e}")
        
        # Create or load session
        if session_id:
            try:
                self.state = ProjectState.load(session_id)
                logger.info(f"Loaded existing session: {session_id}")
            except Exception:
                logger.warning(f"Could not load session {session_id}, creating new one")
                session_id = self._generate_session_id()
                self.state = ProjectState.create_new(session_id)
        else:
            session_id = self._generate_session_id()
            self.state = ProjectState.create_new(session_id)
            logger.info(f"Created new session: {session_id}")
        
        self.session_logger = get_session_logger(session_id)
        self.conversation = ConversationTracker()
        
        # Initialize agents
        self.orchestrator = OrchestratorAgent()
        self.agents = {
            0: IntakeAgent(),
            1: ClarificationAgent(),
            2: DataEngineerAgent(),
            3: ModelSelectorAgent(),
            4: FormulationAgent(),
            5: SolverAgent()
        }
        
        self.file_handler = FileHandler()
    
    @staticmethod
    def _generate_session_id() -> str:
        """Generate unique session ID."""
        return f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    def process_user_input(self, user_message: str, files: list = None) -> str:
        """
        Process user input and generate response.
        
        Args:
            user_message: User's message/question
            files: Optional list of file paths
            
        Returns:
            Agent response
        """
        try:
            # Add to conversation history
            self.conversation.add_message("user", user_message)
            self.state.add_conversation("user", user_message)
            
            # Get orchestration decision
            context = {
                "user_message": user_message,
                "files": files or [],
                "current_state": self.state.get_summary()
            }
            
            orchestration = self.orchestrator.process(context)
            
            if orchestration["status"] != "success":
                return f"Error: {orchestration.get('error_message', 'Unknown error')}"
            
            current_stage = orchestration["outputs"].get("current_stage", 0)
            logger.info(f"Current stage: {current_stage}")
            
            # Route to appropriate agent
            if current_stage in self.agents:
                agent_response = self._process_stage(current_stage, context)
                response_text = self._format_response(agent_response, current_stage)
            else:
                response_text = "Project complete! All stages finished."
            
            # Add to conversation
            self.conversation.add_message("agent", response_text)
            self.state.add_conversation("agent", response_text)
            
            # Save state
            self.state.save()
            
            return response_text
            
        except Exception as e:
            logger.error(f"Error processing input: {e}", exc_info=True)
            return f"I encountered an error: {str(e)}. Please try rephrasing your request."
    
    def _process_stage(self, stage: int, context: dict) -> dict:
        """Process a specific stage."""
        agent = self.agents[stage]
        
        # Enhance context with current state
        enhanced_context = {
            **context,
            "data_inventory": self.state.data_inventory,
            "modeling_brief": self.state.modeling_brief,
            "clean_data": self.state.clean_data_path,
            "model_specification": self.state.model_specification
        }
        
        # Process files if provided
        if context.get("files"):
            file_data = self._load_files(context["files"])
            enhanced_context["file_data"] = file_data
        
        response = agent.process(enhanced_context)
        
        # Update state if successful
        if response["status"] == "success" and response.get("next_stage_ready"):
            self.state.update_stage(stage, response["outputs"])
        
        return response
    
    def _load_files(self, file_paths: list) -> dict:
        """Load and parse files."""
        file_data = {}
        
        for file_path in file_paths:
            try:
                path = Path(file_path)
                
                if path.suffix in ['.xlsx', '.xls']:
                    file_data[path.name] = self.file_handler.read_excel(file_path)
                elif path.suffix == '.csv':
                    file_data[path.name] = self.file_handler.read_csv(file_path)
                elif path.suffix == '.pdf':
                    file_data[path.name] = self.file_handler.read_pdf(file_path)
                elif path.suffix == '.json':
                    file_data[path.name] = self.file_handler.read_json(file_path)
                    
            except Exception as e:
                logger.error(f"Error loading file {file_path}: {e}")
        
        return file_data
    
    def _format_response(self, agent_response: dict, stage: int) -> str:
        """Format agent response for user."""
        status = agent_response.get("status")
        
        if status == "error":
            return f"❌ Error: {agent_response.get('error_message', 'Unknown error')}"
        
        stage_names = {
            0: "Data Intake",
            1: "Clarification",
            2: "Data Engineering",
            3: "Model Selection",
            4: "Formulation",
            5: "Solver"
        }
        
        stage_name = stage_names.get(stage, f"Stage {stage}")
        
        response = f"✅ {stage_name} Complete\n\n"
        
        # Add key outputs
        outputs = agent_response.get("outputs", {})
        
        if stage == 0:  # Intake
            hypothesis = outputs.get("problem_hypothesis", "")
            confidence = outputs.get("confidence", 0)
            response += f"Problem Type: {hypothesis}\n"
            response += f"Confidence: {confidence:.0%}\n"
            
        elif stage == 1:  # Clarification
            objectives = outputs.get("objectives", [])
            if objectives:
                response += f"Objective: {objectives[0].get('type')} {objectives[0].get('target')}\n"
            
        elif stage == 3:  # Model Selection
            model_class = outputs.get("model_class", "")
            solver = outputs.get("solver", {}).get("primary", "")
            response += f"Model Type: {model_class}\n"
            response += f"Solver: {solver}\n"
            
        elif stage == 5:  # Solver
            artifact = outputs.get("artifact", {})
            response += f"Generated: {artifact.get('filepath', '')}\n"
        
        # Add assumptions
        assumptions = agent_response.get("assumptions", [])
        if assumptions:
            response += f"\n📝 Assumptions Made:\n"
            for assumption in assumptions[:3]:  # Show first 3
                if isinstance(assumption, dict):
                    response += f"  • {assumption.get('assumption', assumption)}\n"
                else:
                    response += f"  • {assumption}\n"
        
        # Add questions if needed
        questions = agent_response.get("user_questions", [])
        if questions:
            response += f"\n❓ I need your input:\n"
            for i, question in enumerate(questions, 1):
                response += f"  {i}. {question}\n"
        
        return response
    
    def get_session_info(self) -> dict:
        """Get current session information."""
        return {
            "session_id": self.state.session_id,
            "current_stage": self.state.current_stage,
            "created_at": self.state.created_at,
            **self.state.get_summary()
        }


def print_banner():
    """Print welcome banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║           🎯 Optimization Copilot 🎯                      ║
║                                                           ║
║   Transform your business problems into                  ║
║   solved optimization models                             ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

Type 'help' for commands, 'quit' to exit.
"""
    print(banner)


def print_help():
    """Print help message."""
    help_text = """
Commands:
  help          - Show this help message
  status        - Show current session status
  clear         - Start a new session
  files         - List files in input directory
  quit / exit   - Exit the copilot

Usage:
  Simply describe your optimization problem in natural language.
  You can reference files in the workspace/input directory.

Examples:
  "I need to schedule employees for shifts"
  "Help me optimize my investment portfolio"
  "I want to minimize delivery costs for multiple locations"
"""
    print(help_text)


def main():
    """Main CLI interface."""
    print_banner()
    
    try:
        # Initialize copilot
        copilot = OptimizationCopilot()
        logger.info(f"Started session: {copilot.state.session_id}")
        
        # Main loop
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['quit', 'exit']:
                    print("\n👋 Goodbye! Your session has been saved.")
                    break
                
                elif user_input.lower() == 'help':
                    print_help()
                    continue
                
                elif user_input.lower() == 'status':
                    info = copilot.get_session_info()
                    print(f"\n📊 Session Status:")
                    print(f"  Session ID: {info['session_id']}")
                    print(f"  Current Stage: {info['current_stage']}")
                    print(f"  Stages Completed: {sum(info['stages_completed'].values())}/6")
                    continue
                
                elif user_input.lower() == 'clear':
                    copilot = OptimizationCopilot()
                    print("\n✨ Started new session")
                    continue
                
                elif user_input.lower() == 'files':
                    input_dir = settings.INPUT_DIR
                    files = list(input_dir.glob("*"))
                    if files:
                        print(f"\n📁 Files in {input_dir}:")
                        for f in files:
                            print(f"  • {f.name}")
                    else:
                        print(f"\n📁 No files in {input_dir}")
                    continue
                
                # Process user input
                print("\n🤖 Agent: ", end="", flush=True)
                response = copilot.process_user_input(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\n👋 Interrupted. Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}", exc_info=True)
                print(f"\n❌ Error: {str(e)}")
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n❌ Fatal error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
