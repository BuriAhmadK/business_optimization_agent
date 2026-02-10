"""Data Engineer agent - Stage 2: Data preparation."""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class DataEngineerAgent(BaseAgent):
    """
    Stage 2: Clean and prepare data for optimization.
    
    Outputs:
    - Canonical schema
    - Derived tables (matrices)
    - Data quality report
    - Cleaning log
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("data_engineer", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("data_engineer")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform data to optimization-ready format.
        
        Args:
            context: Dictionary containing:
                - modeling_brief: Dict from clarification stage
                - file_data: Dict - parsed file data
                - data_path: str - path to data files
                
        Returns:
            Standardized response with clean data
        """
        try:
            self.logger.info("Starting data engineering")
            
            modeling_brief = context.get('modeling_brief', {})
            file_data = context.get('file_data', {})
            
            # Build engineering prompt
            prompt = self._build_engineering_prompt(modeling_brief, file_data)
            
            response = self.call_with_json_response(prompt)
            
            self.logger.info(f"Data quality: {response.get('quality_report', {}).get('completeness')}")
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True
            )
            
        except Exception as e:
            self.logger.error(f"Error in data engineering: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_engineering_prompt(
        self,
        modeling_brief: Dict,
        file_data: Dict
    ) -> str:
        """Build prompt for data engineering."""
        return f"""Modeling Brief:
{modeling_brief}

Raw Data:
{file_data}

Transform this data to optimization-ready format:
1. Create stable IDs for all entities
2. Standardize units and time formats
3. Build derived tables (compatibility matrices, cost matrices, etc.)
4. Handle missing data
5. Generate data quality report
"""
