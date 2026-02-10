"""Model Selector agent - Stage 3: Choose optimization approach."""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class ModelSelectorAgent(BaseAgent):
    """
    Stage 3: Map problem to optimization class and solver.
    
    Decision tree:
    - Linear + continuous → LP
    - Linear + binary/integer → MILP
    - Routing with constraints → VRP
    - Portfolio with risk → Convex QP
    - Network structure → Network flow
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("model_selector", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("model_selector")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Choose the right optimization approach.
        
        Args:
            context: Dictionary containing:
                - modeling_brief: Dict
                - clean_data: Dict
                - user_preferences: Dict (optional)
                
        Returns:
            Standardized response with model selection
        """
        try:
            self.logger.info("Selecting optimization model")
            
            modeling_brief = context.get('modeling_brief', {})
            clean_data = context.get('clean_data', {})
            user_preferences = context.get('user_preferences', {})
            
            prompt = self._build_selection_prompt(
                modeling_brief,
                clean_data,
                user_preferences
            )
            
            response = self.call_with_json_response(prompt)
            
            self.logger.info(f"Model class: {response.get('model_class')}")
            self.logger.info(f"Solver: {response.get('solver', {}).get('primary')}")
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True
            )
            
        except Exception as e:
            self.logger.error(f"Error in model selection: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_selection_prompt(
        self,
        modeling_brief: Dict,
        clean_data: Dict,
        user_preferences: Dict
    ) -> str:
        """Build prompt for model selection."""
        return f"""Modeling Brief:
{modeling_brief}

Data Summary:
{clean_data}

User Preferences:
{user_preferences}

Select the appropriate optimization model class and solver.
Consider problem structure, size, and user environment.
"""
