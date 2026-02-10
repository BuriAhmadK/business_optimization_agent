"""Clarification agent - Stage 1: Build optimization contract."""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent
from utils.prompts import get_agent_prompt


class ClarificationAgent(BaseAgent):
    """
    Stage 1: Convert messy requirements to formal optimization contract.
    
    Outputs:
    - Modeling Brief
    - Decision variables
    - Objective function(s)
    - Constraint catalog
    - Assumptions
    """
    
    def __init__(self, api_key: str = None):
        super().__init__("clarification", api_key)
    
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        return get_agent_prompt("clarification")
    
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Build the optimization contract.
        
        Args:
            context: Dictionary containing:
                - data_inventory: Dict from intake stage
                - user_description: str
                - user_answers: Dict (optional) - answers to previous questions
                
        Returns:
            Standardized response with modeling brief
        """
        try:
            self.logger.info("Building optimization contract")
            
            data_inventory = context.get('data_inventory', {})
            user_description = context.get('user_description', '')
            user_answers = context.get('user_answers', {})
            
            # Build contract
            prompt = self._build_contract_prompt(
                data_inventory,
                user_description,
                user_answers
            )
            
            response = self.call_with_json_response(prompt)
            
            self.logger.info(f"Objective: {response.get('objectives', [])}")
            self.logger.info(f"Decision type: {response.get('decisions', {}).get('type')}")
            
            # Check if high-value questions exist
            questions = response.get('high_value_questions', [])
            if questions:
                self.logger.info(f"Generated {len(questions)} high-value questions")
                return self.create_response(
                    status='needs_user_input',
                    outputs=response,
                    next_stage_ready=False,
                    user_questions=questions,
                    assumptions=response.get('assumptions', [])
                )
            
            return self.create_response(
                status='success',
                outputs=response,
                next_stage_ready=True,
                assumptions=response.get('assumptions', [])
            )
            
        except Exception as e:
            self.logger.error(f"Error in clarification: {e}")
            return self.create_response(
                status='error',
                outputs={},
                next_stage_ready=False,
                error_message=str(e)
            )
    
    def _build_contract_prompt(
        self,
        data_inventory: Dict,
        user_description: str,
        user_answers: Dict
    ) -> str:
        """Build prompt for contract creation."""
        prompt = f"""Problem Description: {user_description}

Data Inventory:
{data_inventory}
"""
        
        if user_answers:
            prompt += f"\nUser Answers to Previous Questions:\n"
            for question, answer in user_answers.items():
                prompt += f"Q: {question}\nA: {answer}\n\n"
        
        prompt += """
Create a complete optimization contract including:
1. Decision variables (what are we choosing?)
2. Objective function (what are we optimizing?)
3. Hard constraints (must satisfy)
4. Soft constraints (prefer but not required)
5. Assumptions made
6. High-value questions (max 3, only if critical)
"""
        
        return prompt
    
    def identify_decision_variables(self, context: Dict) -> Dict:
        """
        Determine what choices are being made.
        
        Args:
            context: Problem context
            
        Returns:
            Dictionary describing decision variables
        """
        prompt = f"""Given this problem context:
{context}

Identify the decision variables. What choices need to be made?

Examples:
- Assign employee i to shift j: x_ij ∈ {{0,1}}
- Produce quantity y of product: y ∈ ℝ≥0
- Route vehicle from i to j: r_ij ∈ {{0,1}}

Respond with JSON describing the decision structure.
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response
        except Exception as e:
            self.logger.error(f"Error identifying decisions: {e}")
            return {}
    
    def parse_objectives(self, context: Dict) -> List[Dict]:
        """
        Extract objectives.
        
        Args:
            context: Problem context
            
        Returns:
            List of objective specifications
        """
        prompt = f"""Given this problem context:
{context}

Identify the optimization objectives. What should be minimized or maximized?

Common objectives:
- Minimize: cost, time, distance, makespan, unfairness
- Maximize: profit, revenue, efficiency, coverage, satisfaction

Respond with JSON array of objectives with type, target, and weight (if multi-objective).
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response.get('objectives', [])
        except Exception as e:
            self.logger.error(f"Error parsing objectives: {e}")
            return []
    
    def catalog_constraints(self, context: Dict) -> List[Dict]:
        """
        List all constraints.
        
        Args:
            context: Problem context
            
        Returns:
            List of constraint specifications
        """
        prompt = f"""Given this problem context:
{context}

Catalog ALL constraints - both hard (must satisfy) and soft (prefer but not required).

Common constraint categories:
- Capacity (resources, space, time)
- Assignment (one-to-one, coverage)
- Temporal (precedence, deadlines)
- Resource (availability, qualification)
- Preference (soft constraints)

Respond with JSON array of constraints with description, type (hard/soft), and category.
"""
        
        try:
            response = self.call_with_json_response(prompt)
            return response.get('constraints', [])
        except Exception as e:
            self.logger.error(f"Error cataloging constraints: {e}")
            return []
    
    def generate_high_value_questions(self, context: Dict) -> List[str]:
        """
        Generate max 3 questions that significantly impact model.
        
        Only ask if:
        - Answer changes model structure
        - No reasonable default
        - High impact on results
        
        Args:
            context: Problem context
            
        Returns:
            List of questions (max 3)
        """
        prompt = f"""Given this problem context:
{context}

Generate HIGH-VALUE questions (max 3) that would significantly impact the optimization model.

Only include questions where:
1. Answer changes model structure or objectives
2. No reasonable default exists
3. High impact on solution quality

Avoid questions with obvious defaults or low impact.

Respond with JSON: {{"questions": [str], "rationale": [str]}}
"""
        
        try:
            response = self.call_with_json_response(prompt)
            questions = response.get('questions', [])
            return questions[:3]  # Max 3 questions
        except Exception as e:
            self.logger.error(f"Error generating questions: {e}")
            return []
