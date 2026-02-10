"""Intake agent - Stage 0: Problem understanding and data inventory."""

from typing import Dict, Any, List
from pathlib import Path
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class IntakeAgent(BaseAgent):
    """
    Stage 0: Analyze files and build problem understanding.
    
    Outputs:
    - Data inventory
    - Entity extraction
    - Problem hypothesis
    - Missing items list
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("intake", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("intake")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze files and build initial problem understanding.
        
        Args:
            context: Dictionary containing:
                - files: List[str] - paths to files
                - user_description: str - problem description
                - file_data: Dict (optional) - already parsed file data
                
        Returns:
            Standardized response with data inventory
        """
        try:
            self.logger.info("Starting intake analysis")
            
            files = context.get('files', [])
            user_description = context.get('user_description', '')
            file_data = context.get('file_data', {})
            
            # Build analysis prompt
            prompt = self._build_analysis_prompt(files, user_description, file_data)
            
            # Get analysis from Gemini
            response = self.call_with_json_response(prompt)
            
            self.logger.info(f"Problem hypothesis: {response.get('problem_hypothesis')}")
            self.logger.info(f"Confidence: {response.get('confidence')}")
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True
            )
            
        except Exception as e:
            self.logger.error(f"Error in intake analysis: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_analysis_prompt(
        self,
        files: List[str],
        user_description: str,
        file_data: Dict[str, Any]
    ) -> str:
        """Build prompt for file analysis."""
        prompt = f"""Problem Description: {user_description}

Files Available:
"""
        
        for file_path in files:
            file_name = Path(file_path).name
            prompt += f"- {file_name}\n"
        
        if file_data:
            prompt += "\nFile Data Summary:\n"
            for file_name, data in file_data.items():
                prompt += f"\n{file_name}:\n"
                if isinstance(data, dict):
                    for sheet_name, sheet_info in data.items():
                        if isinstance(sheet_info, dict):
                            prompt += f"  Sheet: {sheet_name}\n"
                            prompt += f"    Columns: {sheet_info.get('columns', [])}\n"
                            prompt += f"    Rows: {sheet_info.get('rows', 0)}\n"
        
        prompt += """
Analyze the problem and files to create a comprehensive data inventory.
Identify entities, relationships, and hypothesize the problem type.
"""
        
        return prompt
    
    def analyze_files(self, file_paths: List[str]) -> Dict:
        """
        Parse all files and extract structure.
        
        Args:
            file_paths: List of file paths to analyze
            
        Returns:
            Dictionary with file analysis results
        """
        # Import here to avoid circular dependency
        from tools.file_handler import FileHandler
        
        file_handler = FileHandler()
        analyzed_files = []
        
        for file_path in file_paths:
            try:
                file_path_obj = Path(file_path)
                
                if not file_path_obj.exists():
                    self.logger.warning(f"File not found: {file_path}")
                    continue
                
                file_info = {
                    "filename": file_path_obj.name,
                    "path": str(file_path),
                    "extension": file_path_obj.suffix
                }
                
                # Parse based on file type
                if file_path_obj.suffix in ['.xlsx', '.xls']:
                    sheets_data = file_handler.read_excel(file_path)
                    sheets = []
                    for sheet_name, df in sheets_data.items():
                        sheets.append({
                            "name": sheet_name,
                            "rows": len(df),
                            "columns": list(df.columns)
                        })
                    file_info["sheets"] = sheets
                    
                elif file_path_obj.suffix == '.csv':
                    df = file_handler.read_csv(file_path)
                    file_info["rows"] = len(df)
                    file_info["columns"] = list(df.columns)
                
                analyzed_files.append(file_info)
                
            except Exception as e:
                self.logger.error(f"Error analyzing file {file_path}: {e}")
        
        return {"files": analyzed_files}
    
    def extract_entities(self, file_data: Dict) -> Dict:
        """
        Use NLP to identify entities (employees, shifts, etc.).
        
        Args:
            file_data: Parsed file data
            
        Returns:
            Dictionary of extracted entities
        """
        # This would use more sophisticated NLP in production
        # For now, we'll rely on Gemini to extract entities from the data structure
        
        prompt = f"""Given this data structure:
{file_data}

Extract key entities and their relationships.
Identify what types of objects are represented (employees, shifts, products, locations, etc.).
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response
        except Exception as e:
            self.logger.error(f"Error extracting entities: {e}")
            return {"entities": {}, "relationships": []}
    
    def classify_problem_type(self, context: Dict) -> str:
        """
        Pattern match to guess problem type.
        
        Args:
            context: Problem context
            
        Returns:
            One of: 'scheduling', 'assignment', 'routing',
                   'portfolio', 'blending', 'facility_location'
        """
        prompt = f"""Given this optimization problem context:
{context}

Classify the problem type. Choose the most appropriate:
- scheduling (shift scheduling, production scheduling)
- assignment (resource allocation, task assignment)
- routing (vehicle routing, delivery optimization)
- portfolio (investment allocation, risk management)
- blending (product mixing, recipe optimization)
- facility_location (warehouse placement, network design)
- other (describe)

Respond with JSON: {{"problem_type": "...", "confidence": 0.0-1.0, "rationale": "..."}}
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response.get('problem_type', 'unknown')
        except Exception:
            return 'unknown'
