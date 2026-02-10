"""Base agent class for all optimization copilot agents."""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json
import google.generativeai as genai
from utils.logger import get_logger
from utils.exceptions import AgentError, APIError
from config import settings


class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    
    Attributes:
        name (str): Agent identifier
        model: Gemini API model instance
        logger: Logging instance
    """
    
    def __init__(self, name: str, api_key: Optional[str] = None):
        """
        Initialize the base agent.
        
        Args:
            name: Agent identifier
            api_key: Gemini API key (optional, uses settings if not provided)
        """
        self.name = name
        self.logger = get_logger(f"agent.{name}")
        
        # Configure Gemini API
        api_key = api_key or settings.GEMINI_API_KEY
        if not api_key:
            raise AgentError("GEMINI_API_KEY not configured")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config={
                "temperature": settings.DEFAULT_TEMPERATURE,
                "max_output_tokens": settings.MAX_TOKENS,
            }
        )
        
        self.logger.info(f"Initialized {name} agent with Gemini model: {settings.GEMINI_MODEL}")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """
        Return the system prompt for this agent.
        
        Returns:
            System prompt string
        """
        pass
    
    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main processing method.
        
        Args:
            context: Input context from previous stage or user
            
        Returns:
            Dict containing:
                - status: 'success' | 'error' | 'needs_user_input'
                - outputs: Agent-specific outputs
                - next_stage_ready: bool
                - user_questions: Optional[List[str]]
                - assumptions: List[str]
        """
        pass
    
    def call_gemini(
        self,
        prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        response_format: str = "text"
    ) -> str:
        """
        Call Gemini API with standard configuration.
        
        Args:
            prompt: User prompt/message
            temperature: Sampling temperature (None uses default)
            max_tokens: Maximum response length (None uses default)
            response_format: 'text' or 'json' - hints for response format
            
        Returns:
            Response text from Gemini
            
        Raises:
            APIError: If API call fails
        """
        try:
            # Build full prompt with system instructions
            system_prompt = self.get_system_prompt()
            
            if response_format == "json":
                full_prompt = f"""{system_prompt}

Respond ONLY with valid JSON. No additional text before or after the JSON.

User request:
{prompt}"""
            else:
                full_prompt = f"""{system_prompt}

{prompt}"""
            
            # Update generation config if custom parameters provided
            generation_config = {
                "temperature": temperature if temperature is not None else settings.DEFAULT_TEMPERATURE,
                "max_output_tokens": max_tokens if max_tokens is not None else settings.MAX_TOKENS,
            }
            
            # Create a new model instance with updated config
            model = genai.GenerativeModel(
                model_name=settings.GEMINI_MODEL,
                generation_config=generation_config
            )
            
            self.logger.debug(f"Calling Gemini API with prompt length: {len(full_prompt)}")
            response = model.generate_content(full_prompt)
            
            if not response or not response.text:
                raise APIError("Empty response from Gemini API")
            
            self.logger.debug(f"Received response length: {len(response.text)}")
            return response.text.strip()
            
        except Exception as e:
            self.logger.error(f"Gemini API error: {e}")
            raise APIError(f"Failed to call Gemini API: {str(e)}")
    
    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Parse JSON response from Gemini, handling markdown code blocks.
        
        Args:
            response: Response text that should contain JSON
            
        Returns:
            Parsed JSON as dictionary
            
        Raises:
            AgentError: If JSON parsing fails
        """
        try:
            # Remove markdown code blocks if present
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            
            return json.loads(response.strip())
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON response: {e}")
            self.logger.error(f"Response text: {response[:500]}...")
            raise AgentError(f"Invalid JSON response from {self.name}: {str(e)}")
    
    def call_with_json_response(
        self,
        prompt: str,
        temperature: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Call Gemini and expect JSON response.
        
        Args:
            prompt: User prompt/message
            temperature: Sampling temperature
            
        Returns:
            Parsed JSON response
        """
        response = self.call_gemini(
            prompt=prompt,
            temperature=temperature,
            response_format="json"
        )
        return self.parse_json_response(response)
    
    def log_assumption(self, assumption: str, rationale: str):
        """
        Log an assumption made by this agent.
        
        Args:
            assumption: The assumption made
            rationale: Why this assumption is reasonable
        """
        self.logger.info(f"ASSUMPTION: {assumption}")
        self.logger.info(f"RATIONALE: {rationale}")
    
    def create_response(
        self,
        status: str,
        outputs: Dict[str, Any],
        next_stage_ready: bool = True,
        user_questions: Optional[List[str]] = None,
        assumptions: Optional[List[str]] = None,
        error_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create standardized response format.
        
        Args:
            status: 'success', 'error', or 'needs_user_input'
            outputs: Agent-specific outputs
            next_stage_ready: Whether ready to proceed to next stage
            user_questions: Questions for the user (if any)
            assumptions: Assumptions made (if any)
            error_message: Error message (if status is 'error')
            
        Returns:
            Standardized response dictionary
        """
        response = {
            "agent": self.name,
            "status": status,
            "outputs": outputs,
            "next_stage_ready": next_stage_ready
        }
        
        if user_questions:
            response["user_questions"] = user_questions
        
        if assumptions:
            response["assumptions"] = assumptions
        
        if error_message:
            response["error_message"] = error_message
        
        return response
