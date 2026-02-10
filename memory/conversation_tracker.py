"""Conversation tracker - Dialogue history management."""

from typing import List, Dict, Any
from datetime import datetime
from utils.logger import get_logger


logger = get_logger(__name__)


class ConversationTracker:
    """
    Track and manage conversation history.
    """
    
    def __init__(self):
        self.messages: List[Dict[str, Any]] = []
        self.logger = logger
    
    def add_message(self, role: str, content: str, metadata: Dict = None):
        """
        Add a message to the conversation.
        
        Args:
            role: 'user' or 'agent'
            content: Message content
            metadata: Additional metadata
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.messages.append(message)
        self.logger.debug(f"Added {role} message to conversation")
    
    def get_recent_messages(self, n: int = 10) -> List[Dict[str, Any]]:
        """
        Get the n most recent messages.
        
        Args:
            n: Number of messages to retrieve
            
        Returns:
            List of recent messages
        """
        return self.messages[-n:] if self.messages else []
    
    def get_all_messages(self) -> List[Dict[str, Any]]:
        """Get all messages."""
        return self.messages.copy()
    
    def get_user_messages(self) -> List[Dict[str, Any]]:
        """Get only user messages."""
        return [msg for msg in self.messages if msg["role"] == "user"]
    
    def get_agent_messages(self) -> List[Dict[str, Any]]:
        """Get only agent messages."""
        return [msg for msg in self.messages if msg["role"] == "agent"]
    
    def clear(self):
        """Clear conversation history."""
        self.messages = []
        self.logger.info("Cleared conversation history")
    
    def get_context_summary(self, max_messages: int = 5) -> str:
        """
        Get a summary of recent conversation for context.
        
        Args:
            max_messages: Maximum number of recent messages to include
            
        Returns:
            Formatted context summary
        """
        recent = self.get_recent_messages(max_messages)
        
        summary = "Recent Conversation:\n"
        for msg in recent:
            role = msg["role"].capitalize()
            content = msg["content"][:200]  # Truncate long messages
            summary += f"{role}: {content}\n"
        
        return summary
    
    def to_dict(self) -> Dict[str, Any]:
        """Export conversation as dictionary."""
        return {
            "messages": self.messages,
            "total_messages": len(self.messages)
        }
