"""Formulation agent - Stage 4: Mathematical model formulation."""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt
from utils.validators import validate_model_formulation


class FormulationAgent(BaseAgent):
    """
    Stage 4: Create mathematical formulation.
    
    Outputs:
    - Sets definition
    - Parameters from data
    - Decision variables
    - Objective function
    - Constraints
    - Traceability map
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("formulation", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("formulation")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create formal mathematical model.
        
        Args:
            context: Dictionary containing:
                - modeling_brief: Dict
                - clean_data: Dict
                - model_class: str
                
        Returns:
            Standardized response with model formulation
        """
        try:
            self.logger.info("Formulating mathematical model")
            
            modeling_brief = context.get('modeling_brief', {})
            clean_data = context.get('clean_data', {})
            model_class = context.get('model_class', 'MILP')
            
            prompt = self._build_formulation_prompt(
                modeling_brief,
                clean_data,
                model_class
            )
            
            response = self.call_with_json_response(prompt)
            
            # Validate formulation
            validation = validate_model_formulation(response)
            if not validation['valid']:
                self.logger.warning(f"Model validation issues: {validation['issues']}")
            
            self.logger.info(f"Formulated {len(response.get('constraints', []))} constraints")
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True
            )
            
        except Exception as e:
            self.logger.error(f"Error in formulation: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_formulation_prompt(
        self,
        modeling_brief: Dict,
        clean_data: Dict,
        model_class: str
    ) -> str:
        """Build prompt for model formulation."""
        return f"""Modeling Brief:
{modeling_brief}

Clean Data:
{clean_data}

Model Class: {model_class}

Create a complete mathematical formulation with:
1. Sets (index sets)
2. Parameters (from data)
3. Decision variables
4. Objective function
5. Constraints
6. Traceability map (constraint → business rule)
"""
