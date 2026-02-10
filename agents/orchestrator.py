"""Orchestrator agent - Main controller that routes tasks and manages workflow."""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class OrchestratorAgent(BaseAgent):
    """
    Main controller that routes tasks and manages workflow.
    
    Responsibilities:
    - Determine current stage
    - Route to appropriate specialist agent
    - Manage project state
    - Decide when to ask user vs make assumptions
    - Maintain conversation flow
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("orchestrator", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("orchestrator")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process user input and route to appropriate agent.
        
        Args:
            context: Dictionary containing:
                - user_message: str
                - files: List[str] (optional)
                - current_state: Dict (optional)
                
        Returns:
            Standardized response with routing decision
        """
        try:
            self.logger.info("Processing orchestration request")
            
            # Build prompt for orchestrator
            prompt = self._build_orchestration_prompt(context)
            
            # Get routing decision from Gemini
            response = self.call_with_json_response(prompt)
            
            self.logger.info(f"Determined current stage: {response.get('current_stage')}")
            self.logger.info(f"Next action: {response.get('next_action')}")
            
            # Log assumptions
            for assumption in response.get('assumptions_made', []):
                self.log_assumption(assumption, "Orchestrator decision")
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True,
                user_questions=response.get('questions', []) if response.get('user_input_needed') else None,
                assumptions=response.get('assumptions_made', [])
            )
            
        except Exception as e:
            self.logger.error(f"Error in orchestration: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_orchestration_prompt(self, context: Dict[str, Any]) -> str:
        """Build the prompt for orchestration decision."""
        user_message = context.get('user_message', '')
        files = context.get('files', [])
        current_state = context.get('current_state', {})
        
        prompt = f"""User Message: {user_message}

Files provided: {', '.join(files) if files else 'None'}

Current Project State:
"""
        
        if current_state:
            if current_state.get('data_inventory'):
                prompt += f"- Data inventory completed: Yes\n"
            if current_state.get('modeling_brief'):
                prompt += f"- Modeling brief completed: Yes\n"
            if current_state.get('clean_data_path'):
                prompt += f"- Data cleaning completed: Yes\n"
            if current_state.get('model_specification'):
                prompt += f"- Model formulation completed: Yes\n"
            if current_state.get('solver_artifact_path'):
                prompt += f"- Solver artifact generated: Yes\n"
            if current_state.get('solution'):
                prompt += f"- Solution obtained: Yes\n"
        else:
            prompt += "- No previous work (new project)\n"
        
        prompt += """
Analyze the situation and determine:
1. What stage (0-6) is the project in?
2. What has been completed?
3. What should happen next?
4. What assumptions can you make?
5. Are there any HIGH-VALUE questions for the user?

Remember: Bias toward action. Only ask questions that significantly impact the model.
"""
        
        return prompt
    
    def determine_stage(self, project_state: Dict) -> int:
        """
        Determine which stage (0-6) the project is in.
        
        Args:
            project_state: Current project state
            
        Returns:
            int: Current stage number (0-6)
        """
        if not project_state.get('data_inventory'):
            return 0
        elif not project_state.get('modeling_brief'):
            return 1
        elif not project_state.get('clean_data_path'):
            return 2
        elif not project_state.get('model_specification'):
            return 3
        elif not project_state.get('solver_artifact_path'):
            return 4
        elif not project_state.get('solution'):
            return 5
        else:
            return 6
    
    def should_ask_user(self, question: str, context: Dict) -> bool:
        """
        Decide if question is high-value enough to ask user.
        
        Only ask if:
        - Answer significantly changes model
        - No reasonable default exists
        - Critical to success
        
        Args:
            question: The question to potentially ask
            context: Current context
            
        Returns:
            bool: True if should ask user
        """
        # Use Gemini to decide
        prompt = f"""Given this question: "{question}"

And this context: {context}

Should we ask the user this question, or can we make a reasonable assumption?

Criteria for asking:
- Question significantly impacts model structure
- No reasonable default exists
- Answer is critical to success

Respond with JSON: {{"should_ask": true/false, "rationale": "explanation"}}
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response.get('should_ask', False)
        except Exception:
            # Default to not asking if we can't decide
            return False
