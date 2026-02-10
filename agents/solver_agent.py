"""Solver agent - Stage 5-6: Build solution artifact and solve."""

from typing import Dict, Any
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class SolverAgent(BaseAgent):
    """
    Stage 5-6: Build solver artifact, execute, diagnose, iterate.
    
    Outputs:
    - Excel workbook OR Python code
    - Solution results
    - Sensitivity analysis
    - Recommendations
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("solver", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("solver")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate solver artifact and solve.
        
        Args:
            context: Dictionary containing:
                - model_specification: Dict
                - clean_data: Dict
                - solver_choice: str ('excel', 'pulp', 'ortools', 'cvxpy')
                - action: str ('generate' or 'solve')
                
        Returns:
            Standardized response with solution or artifact
        """
        try:
            self.logger.info("Processing solver request")
            
            model_spec = context.get('model_specification', {})
            clean_data = context.get('clean_data', {})
            solver_choice = context.get('solver_choice', 'pulp')
            action = context.get('action', 'generate')
            
            if action == 'generate':
                # Generate artifact
                response = self._generate_artifact(model_spec, clean_data, solver_choice)
            else:
                # Solve model
                response = self._solve_model(context)
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True
            )
            
        except Exception as e:
            self.logger.error(f"Error in solver: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _generate_artifact(
        self,
        model_spec: Dict,
        clean_data: Dict,
        solver_choice: str
    ) -> Dict[str, Any]:
        """Generate solver artifact (Excel or Python code)."""
        
        if solver_choice == 'excel':
            artifact_path = self._generate_excel_artifact(model_spec, clean_data)
            artifact_type = 'excel'
        else:
            artifact_path = self._generate_python_artifact(model_spec, clean_data, solver_choice)
            artifact_type = 'python'
        
        return {
            "artifact": {
                "type": artifact_type,
                "filepath": artifact_path,
                "solver": solver_choice
            }
        }
    
    def _generate_excel_artifact(self, model: Dict, data: Dict) -> str:
        """Generate Excel workbook with Solver setup."""
        from tools.excel_generator import ExcelGenerator
        from config import settings
        
        generator = ExcelGenerator()
        filepath = settings.OUTPUT_DIR / "optimization_model.xlsx"
        
        generator.generate_workbook(model, data, filepath)
        
        self.logger.info(f"Generated Excel workbook: {filepath}")
        return str(filepath)
    
    def _generate_python_artifact(
        self,
        model: Dict,
        data: Dict,
        solver: str
    ) -> str:
        """Generate Python optimization code."""
        from tools.code_generator import CodeGenerator
        from config import settings
        
        generator = CodeGenerator()
        filepath = settings.OUTPUT_DIR / "optimization_model.py"
        
        generator.generate_code(model, data, solver, filepath)
        
        self.logger.info(f"Generated Python code: {filepath}")
        return str(filepath)
    
    def _solve_model(self, context: Dict) -> Dict[str, Any]:
        """Execute optimization and return results."""
        
        # This would actually run the solver
        # For now, return a placeholder
        return {
            "solution": {
                "status": "optimal",
                "objective_value": 0.0,
                "solve_time": 0.0,
                "variable_values": {}
            },
            "diagnostics": {
                "feasible": True,
                "issues": [],
                "suggestions": []
            }
        }
    
    def diagnose_infeasibility(self, model: Dict) -> Dict:
        """
        Identify conflicting constraints if infeasible.
        
        Args:
            model: Model specification
            
        Returns:
            Diagnostic information
        """
        prompt = f"""This optimization model is infeasible:
{model}

Identify likely conflicting constraints and suggest relaxations.
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response
        except Exception as e:
            self.logger.error(f"Error diagnosing infeasibility: {e}")
            return {
                "conflicting_constraints": [],
                "suggested_relaxations": []
            }
