"""State manager - Project state persistence."""

from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional, Any
import json
from pathlib import Path
from datetime import datetime
from utils.logger import get_logger
from utils.exceptions import StateError


logger = get_logger(__name__)


@dataclass
class ProjectState:
    """
    Complete state of an optimization project.
    
    Persisted to disk after each stage completion.
    """
    session_id: str
    created_at: str
    current_stage: int
    
    # Stage outputs
    data_inventory: Optional[Dict] = None
    modeling_brief: Optional[Dict] = None
    clean_data_path: Optional[str] = None
    model_specification: Optional[Dict] = None
    solver_artifact_path: Optional[str] = None
    solution: Optional[Dict] = None
    
    # Metadata
    assumptions: List[str] = field(default_factory=list)
    user_preferences: Dict = field(default_factory=dict)
    conversation_history: List[Dict] = field(default_factory=list)
    
    def save(self, workspace_dir: str = "workspace"):
        """
        Persist state to disk.
        
        Args:
            workspace_dir: Workspace directory path
        """
        session_dir = Path(workspace_dir) / "sessions" / self.session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        state_file = session_dir / "project_state.json"
        
        try:
            with open(state_file, 'w') as f:
                json.dump(asdict(self), f, indent=2)
            logger.info(f"Saved project state for session {self.session_id}")
        except Exception as e:
            raise StateError(f"Failed to save project state: {e}")
    
    @classmethod
    def load(cls, session_id: str, workspace_dir: str = "workspace"):
        """
        Load state from disk.
        
        Args:
            session_id: Session identifier
            workspace_dir: Workspace directory path
            
        Returns:
            ProjectState instance
        """
        state_file = Path(workspace_dir) / "sessions" / session_id / "project_state.json"
        
        if not state_file.exists():
            raise StateError(f"No saved state for session {session_id}")
        
        try:
            with open(state_file, 'r') as f:
                data = json.load(f)
            logger.info(f"Loaded project state for session {session_id}")
            return cls(**data)
        except Exception as e:
            raise StateError(f"Failed to load project state: {e}")
    
    @classmethod
    def create_new(cls, session_id: str):
        """
        Create a new project state.
        
        Args:
            session_id: Session identifier
            
        Returns:
            New ProjectState instance
        """
        return cls(
            session_id=session_id,
            created_at=datetime.now().isoformat(),
            current_stage=0
        )
    
    def add_assumption(self, assumption: str, rationale: str):
        """
        Log an assumption made by the system.
        
        Args:
            assumption: The assumption made
            rationale: Why it's reasonable
        """
        self.assumptions.append({
            "assumption": assumption,
            "rationale": rationale,
            "timestamp": datetime.now().isoformat()
        })
    
    def update_stage(self, stage: int, outputs: Dict):
        """
        Progress to next stage with outputs.
        
        Args:
            stage: New stage number
            outputs: Stage outputs
        """
        self.current_stage = stage
        
        # Map outputs to appropriate fields
        stage_mapping = {
            0: ("data_inventory", outputs),
            1: ("modeling_brief", outputs),
            2: ("clean_data_path", outputs.get("data_path")),
            3: ("model_specification", outputs),
            4: ("solver_artifact_path", outputs.get("artifact_path")),
            5: ("solution", outputs)
        }
        
        if stage in stage_mapping:
            field_name, value = stage_mapping[stage]
            setattr(self, field_name, value)
        
        self.save()
        logger.info(f"Updated to stage {stage}")
    
    def add_conversation(self, role: str, message: str):
        """
        Add message to conversation history.
        
        Args:
            role: 'user' or 'agent'
            message: Message content
        """
        self.conversation_history.append({
            "role": role,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of current state."""
        return {
            "session_id": self.session_id,
            "current_stage": self.current_stage,
            "stages_completed": {
                "data_inventory": self.data_inventory is not None,
                "modeling_brief": self.modeling_brief is not None,
                "clean_data": self.clean_data_path is not None,
                "model_specification": self.model_specification is not None,
                "solver_artifact": self.solver_artifact_path is not None,
                "solution": self.solution is not None
            },
            "assumptions_count": len(self.assumptions),
            "conversation_length": len(self.conversation_history)
        }
