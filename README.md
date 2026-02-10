# Optimization Copilot

A general-purpose AI agent system that transforms any business optimization problem into a solved mathematical model. Not just a scheduling bot—a complete problem-to-solver compiler with conversational AI.

## Table of Contents
- [Overview](#overview)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Agent Specifications](#agent-specifications)
- [Setup Instructions](#setup-instructions)
- [Development Guidelines](#development-guidelines)
- [Technical Implementation Details](#technical-implementation-details)
- [Usage Examples](#usage-examples)

---

## Overview

### What It Does
Converts messy business problems (spreadsheets, PDFs, natural language) into:
- Clean mathematical optimization models
- Runnable solver artifacts (Excel Solver or Python code)
- Actionable results with explanations

### Problem Types Supported
- Linear Programming (LP): Blending, budgeting, allocation
- Mixed-Integer Linear Programming (MILP): Scheduling, assignment, facility location
- Vehicle Routing Problems (VRP): Logistics, delivery optimization
- Portfolio Optimization: Investment allocation, risk management
- Network Flow: Supply chain, transportation
- And more: Adapts to problem structure

### Key Features
- **Zero optimization expertise required** from users
- **Adaptive**: Chooses the right mathematical approach automatically
- **Explainable**: Every constraint traced to business rule
- **Multi-format output**: Excel workbooks or Python scripts
- **Iterative refinement**: Handles infeasibility, suggests improvements

---

## Project Structure

```
optimization-copilot/
│
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment variables template
├── .gitignore                       # Git ignore patterns
│
├── main.py                          # Entry point - terminal interaction
├── config/
│   ├── __init__.py
│   ├── settings.py                  # Configuration management
│   └── model_templates/             # Optimization model templates
│       ├── lp_template.py
│       ├── milp_template.py
│       └── vrp_template.py
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py                # Abstract base class for all agents
│   ├── orchestrator.py              # Main controller agent
│   ├── intake_agent.py              # Stage 0: Problem understanding
│   ├── clarification_agent.py       # Stage 1: Decision contract
│   ├── data_engineer_agent.py       # Stage 2: Data preparation
│   ├── model_selector_agent.py      # Stage 3: Model selection
│   ├── formulation_agent.py         # Stage 4: Mathematical formulation
│   └── solver_agent.py              # Stage 5-6: Solving & iteration
│
├── tools/
│   ├── __init__.py
│   ├── file_handler.py              # File I/O operations
│   ├── data_analyzer.py             # Data profiling & quality
│   ├── solver_templates.py          # Code generation templates
│   ├── excel_generator.py           # Excel workbook creation
│   └── code_generator.py            # Python solver code generation
│
├── memory/
│   ├── __init__.py
│   ├── state_manager.py             # Project state persistence
│   ├── conversation_tracker.py      # Dialogue history
│   └── knowledge_base/              # RAG vector store
│       ├── chromadb/                # Vector database files
│       └── metadata/
│           └── problem_index.json   # Human-readable index
│
├── workspace/                        # User working directory (gitignored)
│   ├── input/                       # User-provided files
│   ├── output/                      # Generated deliverables
│   ├── temp/                        # Intermediate artifacts
│   └── sessions/                    # Historical sessions
│
├── utils/
│   ├── __init__.py
│   ├── prompts.py                   # System prompts for agents
│   ├── validators.py                # Data & model validation
│   ├── logger.py                    # Logging configuration
│   └── exceptions.py                # Custom exception classes
│
├── tests/
│   ├── __init__.py
│   ├── test_agents/                 # Agent unit tests
│   ├── test_tools/                  # Tool unit tests
│   ├── test_integration/            # Integration tests
│   └── fixtures/                    # Test data
│       ├── sample_scheduling.xlsx
│       ├── sample_portfolio.csv
│       └── sample_routing.xlsx
│
└── scripts/
    ├── init_rag.py                  # Initialize RAG knowledge base
    ├── run_tests.py                 # Test runner
    └── sample_problems/             # Example problems for testing
        ├── shift_scheduling.py
        ├── portfolio_optimization.py
        └── vehicle_routing.py
```

---

## Architecture

### Multi-Agent System Design

**Hierarchical structure** with centralized orchestration:

```
User (Terminal CLI)
    ↓
Orchestrator Agent (Router & State Manager)
    ↓
├── Intake Agent          (Stage 0: Data inventory & problem classification)
├── Clarification Agent   (Stage 1: Build optimization contract)
├── Data Engineer Agent   (Stage 2: Data cleaning & preparation)
├── Model Selector Agent  (Stage 3: Choose optimization approach)
├── Formulation Agent     (Stage 4: Write mathematical model)
└── Solver Agent          (Stage 5-6: Generate & run solution)
```

### Workflow Stages

**Stage 0 - Intake**: "What are we optimizing, and what do we have?"
- Parse uploaded files (Excel, CSV, PDF)
- Extract entities and relationships
- Classify problem type
- Create data inventory

**Stage 1 - Clarify**: "Decision + objective + constraints"
- Identify decision variables
- Define objective function(s)
- Catalog hard/soft constraints
- Document assumptions
- Output: Modeling Brief

**Stage 2 - Data Engineering**: "Make it model-ready"
- Normalize schema (IDs, units, time formats)
- Build derived tables (cost matrices, compatibility tables)
- Handle missing data and outliers
- Generate data quality report

**Stage 3 - Model Selection**: "Choose the right math"
- Map problem to optimization class (LP, MILP, VRP, etc.)
- Select solver environment (Excel vs Python)
- Consider scale and user preferences
- Output: Model Choice Note

**Stage 4 - Formulation**: "Write the formal model"
- Define sets, parameters, variables
- Write objective function
- Write constraints
- Create traceability map (business rule → math)

**Stage 5 - Build**: "Generate runnable artifact"
- Create Excel workbook with Solver setup OR
- Generate Python code (PuLP/OR-Tools/CVXPY)
- Include instructions and documentation

**Stage 6 - Solve & Iterate**: "Run, diagnose, refine"
- Execute optimization
- Diagnose infeasibility
- Perform sensitivity analysis
- Suggest model refinements

---

## Agent Specifications

### Base Agent Class

All agents inherit from `BaseAgent`:

```python
# agents/base_agent.py

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import anthropic
from utils.logger import get_logger

class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    
    Attributes:
        name (str): Agent identifier
        client (anthropic.Anthropic): Claude API client
        logger: Logging instance
    """
    
    def __init__(self, name: str, api_key: str):
        self.name = name
        self.client = anthropic.Anthropic(api_key=api_key)
        self.logger = get_logger(f"agent.{name}")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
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
    
    def call_claude(
        self, 
        messages: list, 
        temperature: float = 0.0,
        max_tokens: int = 4000
    ) -> str:
        """
        Call Claude API with standard configuration.
        
        Args:
            messages: List of message dicts
            temperature: Sampling temperature (0 for deterministic)
            max_tokens: Maximum response length
            
        Returns:
            Response text from Claude
        """
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=max_tokens,
                temperature=temperature,
                system=self.get_system_prompt(),
                messages=messages
            )
            return response.content[0].text
        except Exception as e:
            self.logger.error(f"Claude API error: {e}")
            raise
```

### 1. Orchestrator Agent

**Purpose**: Route tasks, manage state, minimize user questions

**Key Methods**:
```python
# agents/orchestrator.py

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
    
    def determine_stage(self, project_state: Dict) -> int:
        """
        Determine which stage (0-6) the project is in.
        
        Returns:
            int: Current stage number
        """
        # Implementation logic
        pass
    
    def route_to_agent(self, stage: int, context: Dict) -> Dict:
        """Route work to the appropriate agent based on stage."""
        pass
    
    def should_ask_user(self, question: str, context: Dict) -> bool:
        """
        Decide if question is high-value enough to ask user.
        
        Only ask if:
        - Answer significantly changes model
        - No reasonable default exists
        - Critical to success
        
        Returns:
            bool: True if should ask user
        """
        pass
    
    def log_assumption(self, assumption: str, rationale: str):
        """Log an assumption made on user's behalf."""
        pass
```

**System Prompt**:
```python
def get_system_prompt(self) -> str:
    return """You are the Orchestrator for an Operations Optimization Copilot.

Your responsibilities:
1. Understand the user's optimization problem from description + files
2. Determine current stage (0-6) based on existing information
3. Delegate work to specialized agents
4. MINIMIZE user questions - only ask HIGH-VALUE questions
5. Make reasonable assumptions and document them
6. Keep user informed without overwhelming

Stage determination logic:
- Stage 0: No data inventory exists
- Stage 1: Data understood but objective/constraints unclear
- Stage 2: Decision contract exists but data not cleaned
- Stage 3: Clean data but no model approach selected
- Stage 4: Approach selected but no formal model
- Stage 5: Model exists but no runnable artifact
- Stage 6: Artifact exists, now solving/refining

Output format (JSON):
{
  "current_stage": int,
  "completed": "description",
  "next_action": "description",
  "assumptions_made": [list],
  "user_input_needed": bool,
  "questions": [list] // only if truly necessary
}

Principles:
- Bias toward action over clarification
- Default to sensible assumptions
- Only ask questions that change the model significantly
- Be transparent about what you assume
"""
```

### 2. Intake Agent

**Purpose**: Build initial problem understanding

```python
# agents/intake_agent.py

class IntakeAgent(BaseAgent):
    """
    Stage 0: Analyze files and build problem understanding.
    
    Outputs:
    - Data inventory
    - Entity extraction
    - Problem hypothesis
    - Missing items list
    """
    
    def analyze_files(self, file_paths: List[str]) -> Dict:
        """
        Parse all files and extract structure.
        
        Returns:
            {
                "data_inventory": [...],
                "entities": {...},
                "relationships": [...],
                "problem_hypothesis": str,
                "missing_items": [...],
                "confidence": float
            }
        """
        pass
    
    def extract_entities(self, file_data: Dict) -> Dict:
        """Use NLP to identify entities (employees, shifts, etc.)."""
        pass
    
    def classify_problem_type(self, context: Dict) -> str:
        """
        Pattern match to guess problem type.
        
        Returns:
            One of: 'scheduling', 'assignment', 'routing', 
                    'portfolio', 'blending', 'facility_location'
        """
        pass
```

**System Prompt**:
```python
def get_system_prompt(self) -> str:
    return """You are the Intake Agent. Analyze files and problem description.

Tasks:
1. DATA INVENTORY:
   - List all files, sheets, tables
   - Note: column names, data types, row counts
   - Identify time granularity (hourly, daily, monthly)

2. EXTRACT ENTITIES & RELATIONSHIPS:
   - Key objects: employees, machines, products, locations, etc.
   - Connections: skills, distances, costs, compatibility
   
3. HYPOTHESIZE PROBLEM TYPE (don't commit):
   - Scheduling? Assignment? Routing? Portfolio? Blending?
   - Multiple types may apply
   
4. FLAG MISSING/UNCLEAR ITEMS:
   - What data might be needed but isn't present?
   - What's ambiguous?

Output JSON schema:
{
  "data_inventory": [
    {
      "filename": str,
      "sheets": [{"name": str, "rows": int, "columns": [str]}]
    }
  ],
  "entities": {
    "employees": ["Alice", "Bob"],
    "shifts": ["Morning", "Evening"],
    "locations": ["Store A", "Store B"]
  },
  "relationships": [
    {"type": "qualification", "from": "employee", "to": "shift"},
    {"type": "distance", "from": "location", "to": "location"}
  ],
  "problem_hypothesis": "Employee shift scheduling with qualification constraints",
  "missing_items": ["shift preferences", "overtime costs"],
  "confidence": 0.85
}

Be thorough but concise. Avoid over-speculation.
"""
```

### 3. Clarification Agent

**Purpose**: Build the optimization contract

```python
# agents/clarification_agent.py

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
    
    def build_contract(self, data_inventory: Dict, problem_hypothesis: str) -> Dict:
        """
        Create the modeling brief.
        
        Returns:
            {
                "decisions": {...},
                "objectives": [...],
                "constraints": [...],
                "assumptions": [...],
                "success_metrics": [...],
                "high_value_questions": [...]
            }
        """
        pass
    
    def identify_decision_variables(self, context: Dict) -> Dict:
        """Determine what choices are being made."""
        pass
    
    def parse_objectives(self, context: Dict) -> List[Dict]:
        """
        Extract objectives.
        
        Returns:
            [
                {
                    "type": "minimize" | "maximize",
                    "target": "cost" | "profit" | "time" | "fairness",
                    "weight": float // if multi-objective
                }
            ]
        """
        pass
    
    def catalog_constraints(self, context: Dict) -> List[Dict]:
        """
        List all constraints.
        
        Returns:
            [
                {
                    "description": str,
                    "type": "hard" | "soft",
                    "category": "capacity" | "assignment" | "temporal" | "resource"
                }
            ]
        """
        pass
    
    def generate_high_value_questions(self, context: Dict) -> List[str]:
        """
        Generate max 3 questions that significantly impact model.
        
        Only ask if:
        - Answer changes model structure
        - No reasonable default
        - High impact on results
        """
        pass
```

**System Prompt**: *(See detailed prompt in full design above)*

### 4. Data Engineer Agent

**Purpose**: Transform raw data to optimization-ready format

```python
# agents/data_engineer_agent.py

class DataEngineerAgent(BaseAgent):
    """
    Stage 2: Clean and prepare data for optimization.
    
    Outputs:
    - Canonical schema
    - Derived tables (matrices)
    - Data quality report
    - Cleaning log
    """
    
    def create_canonical_schema(self, raw_data: Dict) -> Dict:
        """
        Normalize:
        - Stable IDs for all entities
        - Consistent units (PKR/hr, km, minutes)
        - Time format standardization
        """
        pass
    
    def build_derived_tables(self, schema: Dict, problem_type: str) -> Dict:
        """
        Create:
        - Compatibility matrices (binary 0/1)
        - Cost matrices (assignment costs)
        - Distance/time matrices (routing)
        - Scenario tables (stochastic optimization)
        """
        pass
    
    def handle_missing_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Impute missing values with documentation."""
        pass
    
    def detect_quality_issues(self, data: Dict) -> Dict:
        """
        Find:
        - Missing values
        - Duplicates
        - Impossible values
        - Outliers
        
        Returns quality report
        """
        pass
```

### 5. Model Selector Agent

**Purpose**: Choose optimization approach and solver

```python
# agents/model_selector_agent.py

class ModelSelectorAgent(BaseAgent):
    """
    Stage 3: Map problem to optimization class and solver.
    
    Decision tree:
    - Linear + continuous → LP
    - Linear + binary/integer → MILP
    - Routing with constraints → VRP
    - Portfolio with risk → Convex QP
    - Network structure → Network flow
    - Uncertainty → Stochastic/robust
    """
    
    def select_model_class(self, problem_spec: Dict) -> str:
        """
        Returns one of:
        'LP', 'MILP', 'VRP', 'TSP', 'QP', 'network_flow', 
        'stochastic', 'simulation_based'
        """
        pass
    
    def select_solver(self, model_class: str, scale: Dict, user_prefs: Dict) -> Dict:
        """
        Choose solver based on:
        - Problem size
        - User environment (Excel vs Python)
        - Performance requirements
        
        Returns:
            {
                "primary": "pulp" | "ortools" | "cvxpy" | "excel_solver",
                "fallback": str,
                "rationale": str
            }
        """
        pass
    
    def estimate_complexity(self, problem_spec: Dict) -> Dict:
        """
        Estimate:
        - Number of variables
        - Number of constraints
        - Expected solve time
        - Memory requirements
        """
        pass
```

### 6. Formulation Agent

**Purpose**: Write formal mathematical model

```python
# agents/formulation_agent.py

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
    
    def formulate_model(self, modeling_brief: Dict, clean_data: Dict) -> Dict:
        """
        Create complete mathematical specification.
        
        Returns:
            {
                "sets": {...},
                "parameters": {...},
                "variables": {...},
                "objective": {...},
                "constraints": [...],
                "traceability": {...}
            }
        """
        pass
    
    def create_traceability_map(self, constraints: List, business_rules: List) -> Dict:
        """Map each business rule to its mathematical constraint."""
        pass
    
    def validate_formulation(self, model: Dict) -> List[str]:
        """
        Check for common errors:
        - Index consistency
        - Unbounded variables
        - Missing constraints
        - Dimension mismatches
        """
        pass
```

### 7. Solver Agent

**Purpose**: Generate solution artifact and solve

```python
# agents/solver_agent.py

class SolverAgent(BaseAgent):
    """
    Stage 5-6: Build solver artifact, execute, diagnose, iterate.
    
    Outputs:
    - Excel workbook OR Python code
    - Solution results
    - Sensitivity analysis
    - Recommendations
    """
    
    def generate_excel_artifact(self, model: Dict, data: Dict) -> str:
        """
        Create Excel workbook with:
        - Input data tabs
        - Decision variable tables
        - Objective cell
        - Constraint cells
        - Solver setup instructions
        
        Returns: filepath to workbook
        """
        pass
    
    def generate_python_artifact(self, model: Dict, solver: str) -> str:
        """
        Generate complete Python script with:
        - Data loading
        - Model building (PuLP/OR-Tools/CVXPY)
        - Solving
        - Results export
        - Visualization
        
        Returns: filepath to .py file
        """
        pass
    
    def solve_model(self, artifact_path: str) -> Dict:
        """
        Execute the optimization.
        
        Returns:
            {
                "status": "optimal" | "infeasible" | "unbounded",
                "objective_value": float,
                "solve_time": float,
                "solution": {...}
            }
        """
        pass
    
    def diagnose_infeasibility(self, model: Dict) -> Dict:
        """
        If infeasible, identify conflicting constraints.
        
        Returns:
            {
                "conflicting_constraints": [list],
                "suggested_relaxations": [list]
            }
        """
        pass
    
    def perform_sensitivity_analysis(self, solution: Dict) -> Dict:
        """
        Compute:
        - Shadow prices (LP)
        - Cost drivers
        - Constraint utilization
        - What-if scenarios
        """
        pass
    
    def suggest_refinements(self, results: Dict) -> List[str]:
        """
        Recommend model improvements:
        - Add fairness constraint
        - Consider robustness
        - Limit overtime
        - Add service levels
        """
        pass
```

---

## Setup Instructions

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git
- Anthropic API key

### Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd optimization-copilot
```

2. **Create virtual environment**:
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

5. **Initialize knowledge base**:
```bash
python scripts/init_rag.py
```

6. **Run tests**:
```bash
python scripts/run_tests.py
```

7. **Start the copilot**:
```bash
python main.py
```

---

## Development Guidelines

### Python Coding Standards

**PEP 8 Compliance**:
- Use 4 spaces for indentation (no tabs)
- Max line length: 88 characters (Black formatter standard)
- Use snake_case for functions and variables
- Use PascalCase for class names
- Use UPPER_CASE for constants

**Type Hints**:
```python
from typing import Dict, List, Optional, Any, Tuple

def process_data(
    input_data: Dict[str, Any],
    threshold: float = 0.5
) -> Tuple[List[str], int]:
    """Always include type hints for function signatures."""
    pass
```

**Docstrings**:
```python
def example_function(param1: str, param2: int) -> Dict:
    """
    Brief one-line description.
    
    Longer description if needed. Explain what the function does,
    not how it does it (that's what code is for).
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Dictionary containing:
            - key1: Description
            - key2: Description
            
    Raises:
        ValueError: When param2 is negative
        
    Example:
        >>> result = example_function("test", 5)
        >>> print(result["key1"])
    """
    pass
```

**Error Handling**:
```python
# Use custom exceptions
from utils.exceptions import DataValidationError, ModelInfeasibleError

try:
    result = process_data(data)
except DataValidationError as e:
    logger.error(f"Data validation failed: {e}")
    # Handle gracefully, don't crash
    return fallback_result()
except Exception as e:
    logger.critical(f"Unexpected error: {e}")
    raise
```

**Logging**:
```python
from utils.logger import get_logger

logger = get_logger(__name__)

# Use appropriate levels
logger.debug("Detailed debugging info")
logger.info("Normal operational messages")
logger.warning("Warning messages")
logger.error("Error messages")
logger.critical("Critical failures")
```

### File Organization

**Module Structure**:
```python
# agents/example_agent.py

"""
Module docstring explaining what this agent does.
"""

from typing import Dict, Any
import logging

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pandas as pd
import anthropic

# Local imports
from agents.base_agent import BaseAgent
from utils.validators import validate_data
from utils.exceptions import ValidationError

# Constants
DEFAULT_TEMPERATURE = 0.0
MAX_RETRIES = 3

# Class definition
class ExampleAgent(BaseAgent):
    """Agent docstring."""
    
    def __init__(self, config: Dict):
        """Constructor."""
        super().__init__("example", config["api_key"])
        self.config = config
    
    # Public methods
    def process(self, context: Dict) -> Dict:
        """Main processing method."""
        pass
    
    # Private methods
    def _helper_method(self, data: Any) -> Any:
        """Private helper (single underscore prefix)."""
        pass
```

### Testing Requirements

**Unit Tests**:
```python
# tests/test_agents/test_intake_agent.py

import unittest
from unittest.mock import Mock, patch
from agents.intake_agent import IntakeAgent

class TestIntakeAgent(unittest.TestCase):
    """Test suite for IntakeAgent."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.agent = IntakeAgent(api_key="test-key")
        self.sample_data = {...}
    
    def test_analyze_files_success(self):
        """Test successful file analysis."""
        result = self.agent.analyze_files(["test.xlsx"])
        self.assertIn("data_inventory", result)
        self.assertIsInstance(result["entities"], dict)
    
    def test_analyze_files_invalid_path(self):
        """Test handling of invalid file path."""
        with self.assertRaises(FileNotFoundError):
            self.agent.analyze_files(["nonexistent.xlsx"])
    
    @patch('agents.intake_agent.pd.read_excel')
    def test_analyze_files_mocked(self, mock_read):
        """Test with mocked file reading."""
        mock_read.return_value = pd.DataFrame(...)
        result = self.agent.analyze_files(["test.xlsx"])
        mock_read.assert_called_once()
```

**Integration Tests**:
```python
# tests/test_integration/test_full_workflow.py

def test_scheduling_problem_end_to_end():
    """Test complete workflow from problem to solution."""
    # Set up
    orchestrator = OrchestratorAgent(...)
    
    # Stage 0: Intake
    result = orchestrator.process({
        "user_message": "I need shift scheduling",
        "files": ["tests/fixtures/sample_scheduling.xlsx"]
    })
    assert result["current_stage"] == 1
    
    # Stage 1: Clarification
    # ... continue through all stages
```

### Git Workflow

**Branch Naming**:
- `feature/agent-intake` - New features
- `fix/data-validation-bug` - Bug fixes
- `refactor/orchestrator-routing` - Code refactoring
- `docs/readme-update` - Documentation

**Commit Messages**:
```
feat(intake): add entity extraction from PDF files

- Implemented PDF text extraction using PyPDF2
- Added entity recognition for employee names
- Updated tests to cover PDF parsing

Closes #42
```

**Pull Request Template**:
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No new warnings
- [ ] Tests pass locally
```

---

## Technical Implementation Details

### 1. RAG System for Problem Retrieval

**Vector Database Setup**:
```python
# memory/knowledge_base/__init__.py

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

class KnowledgeBase:
    """
    RAG system for retrieving similar past problems and solutions.
    
    Collections:
    - past_problems: Solved optimization cases
    - formulation_patterns: Constraint templates
    - user_preferences: Historical user choices
    """
    
    def __init__(self, persist_directory: str = "memory/knowledge_base/chromadb"):
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        self._initialize_collections()
    
    def _initialize_collections(self):
        """Create or load vector store collections."""
        self.problems_collection = self.client.get_or_create_collection(
            name="past_problems",
            metadata={"hnsw:space": "cosine"}
        )
        self.patterns_collection = self.client.get_or_create_collection(
            name="formulation_patterns"
        )
        self.preferences_collection = self.client.get_or_create_collection(
            name="user_preferences"
        )
    
    def store_problem(
        self, 
        problem_description: str,
        model_spec: Dict,
        solution: Dict,
        metadata: Dict
    ):
        """
        Store a solved problem for future retrieval.
        
        Args:
            problem_description: Natural language problem statement
            model_spec: Mathematical formulation
            solution: Optimal solution found
            metadata: Tags, problem type, data schema, etc.
        """
        embedding = self.encoder.encode(problem_description).tolist()
        
        self.problems_collection.add(
            embeddings=[embedding],
            documents=[problem_description],
            metadatas=[{
                "problem_type": metadata.get("problem_type"),
                "model_class": metadata.get("model_class"),
                "num_variables": metadata.get("num_variables"),
                "solve_time": metadata.get("solve_time"),
                **metadata
            }],
            ids=[f"problem_{metadata['timestamp']}"]
        )
        
        # Store full model spec separately
        self._store_json(
            f"memory/knowledge_base/metadata/problems/{metadata['timestamp']}.json",
            {
                "description": problem_description,
                "model": model_spec,
                "solution": solution,
                "metadata": metadata
            }
        )
    
    def retrieve_similar_problems(
        self, 
        query: str, 
        n_results: int = 3,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Find similar past problems.
        
        Args:
            query: Problem description or keywords
            n_results: Number of results to return
            filters: Metadata filters (e.g., {"problem_type": "scheduling"})
            
        Returns:
            List of similar problems with model specs
        """
        query_embedding = self.encoder.encode(query).tolist()
        
        results = self.problems_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filters
        )
        
        # Load full specs
        similar_problems = []
        for doc_id in results['ids'][0]:
            timestamp = doc_id.replace("problem_", "")
            full_spec = self._load_json(
                f"memory/knowledge_base/metadata/problems/{timestamp}.json"
            )
            similar_problems.append(full_spec)
        
        return similar_problems
    
    def store_formulation_pattern(
        self,
        pattern_name: str,
        description: str,
        template: Dict,
        examples: List[str]
    ):
        """Store reusable constraint or objective patterns."""
        embedding = self.encoder.encode(description).tolist()
        
        self.patterns_collection.add(
            embeddings=[embedding],
            documents=[description],
            metadatas=[{
                "pattern_name": pattern_name,
                "examples": ",".join(examples)
            }],
            ids=[f"pattern_{pattern_name}"]
        )
        
        self._store_json(
            f"memory/knowledge_base/metadata/patterns/{pattern_name}.json",
            template
        )
```

### 2. State Management

**Project State Schema**:
```python
# memory/state_manager.py

from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
import json
from pathlib import Path
from datetime import datetime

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
    assumptions: List[str] = None
    user_preferences: Dict = None
    conversation_history: List[Dict] = None
    
    def __post_init__(self):
        if self.assumptions is None:
            self.assumptions = []
        if self.user_preferences is None:
            self.user_preferences = {}
        if self.conversation_history is None:
            self.conversation_history = []
    
    def save(self, workspace_dir: str = "workspace"):
        """Persist state to disk."""
        session_dir = Path(workspace_dir) / "sessions" / self.session_id
        session_dir.mkdir(parents=True, exist_ok=True)
        
        state_file = session_dir / "project_state.json"
        with open(state_file, 'w') as f:
            json.dump(asdict(self), f, indent=2)
    
    @classmethod
    def load(cls, session_id: str, workspace_dir: str = "workspace"):
        """Load state from disk."""
        state_file = Path(workspace_dir) / "sessions" / session_id / "project_state.json"
        
        if not state_file.exists():
            raise FileNotFoundError(f"No saved state for session {session_id}")
        
        with open(state_file, 'r') as f:
            data = json.load(f)
        
        return cls(**data)
    
    def add_assumption(self, assumption: str, rationale: str):
        """Log an assumption made by the system."""
        self.assumptions.append({
            "assumption": assumption,
            "rationale": rationale,
            "timestamp": datetime.now().isoformat()
        })
    
    def update_stage(self, stage: int, outputs: Dict):
        """Progress to next stage with outputs."""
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
            field, value = stage_mapping[stage]
            setattr(self, field, value)
        
        self.save()
```

### 3. Tool Implementations

**File Handler**:
```python
# tools/file_handler.py

import pandas as pd
from pathlib import Path
from typing import Dict, List, Union
import PyPDF2
from openpyxl import load_workbook, Workbook

class FileHandler:
    """
    Unified interface for reading/writing various file formats.
    
    Supported formats:
    - Excel (.xlsx, .xls)
    - CSV (.csv)
    - PDF (.pdf)
    - JSON (.json)
    """
    
    @staticmethod
    def read_excel(filepath: Union[str, Path]) -> Dict[str, pd.DataFrame]:
        """
        Read all sheets from Excel file.
        
        Args:
            filepath: Path to Excel file
            
        Returns:
            Dictionary mapping sheet names to DataFrames
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file is not valid Excel
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            excel_file = pd.ExcelFile(filepath)
            sheets = {}
            for sheet_name in excel_file.sheet_names:
                sheets[sheet_name] = pd.read_excel(excel_file, sheet_name=sheet_name)
            return sheets
        except Exception as e:
            raise ValueError(f"Error reading Excel file: {e}")
    
    @staticmethod
    def read_csv(filepath: Union[str, Path], **kwargs) -> pd.DataFrame:
        """
        Read CSV file with automatic encoding detection.
        
        Args:
            filepath: Path to CSV file
            **kwargs: Additional arguments for pd.read_csv
            
        Returns:
            DataFrame
        """
        filepath = Path(filepath)
        
        # Try common encodings
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        
        for encoding in encodings:
            try:
                return pd.read_csv(filepath, encoding=encoding, **kwargs)
            except UnicodeDecodeError:
                continue
        
        raise ValueError(f"Could not decode CSV file with common encodings")
    
    @staticmethod
    def extract_pdf_text(filepath: Union[str, Path]) -> str:
        """
        Extract text from PDF file.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Extracted text as string
        """
        filepath = Path(filepath)
        
        with open(filepath, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        
        return text
    
    @staticmethod
    def write_excel(
        data: Dict[str, pd.DataFrame],
        filepath: Union[str, Path],
        formatting: Optional[Dict] = None
    ):
        """
        Write multiple DataFrames to Excel sheets.
        
        Args:
            data: Dictionary mapping sheet names to DataFrames
            filepath: Output path
            formatting: Optional formatting instructions
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            for sheet_name, df in data.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Apply formatting if provided
        if formatting:
            wb = load_workbook(filepath)
            # Apply formatting logic here
            wb.save(filepath)
    
    @staticmethod
    def write_csv(df: pd.DataFrame, filepath: Union[str, Path]):
        """Write DataFrame to CSV."""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(filepath, index=False)
```

**Data Analyzer**:
```python
# tools/data_analyzer.py

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class DataProfile:
    """Profile of a dataset."""
    num_rows: int
    num_columns: int
    column_types: Dict[str, str]
    missing_values: Dict[str, int]
    duplicates: int
    numeric_stats: Dict[str, Dict]
    
class DataAnalyzer:
    """
    Data profiling and quality analysis.
    
    Capabilities:
    - Profile DataFrames (types, stats, quality)
    - Detect outliers (IQR, Z-score)
    - Find duplicates
    - Check data consistency
    """
    
    @staticmethod
    def profile_dataframe(df: pd.DataFrame) -> DataProfile:
        """
        Generate comprehensive data profile.
        
        Args:
            df: DataFrame to profile
            
        Returns:
            DataProfile object with statistics
        """
        # Basic info
        num_rows, num_columns = df.shape
        
        # Data types
        column_types = df.dtypes.astype(str).to_dict()
        
        # Missing values
        missing_values = df.isnull().sum().to_dict()
        
        # Duplicates
        duplicates = df.duplicated().sum()
        
        # Numeric statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        numeric_stats = {}
        for col in numeric_cols:
            numeric_stats[col] = {
                'mean': df[col].mean(),
                'median': df[col].median(),
                'std': df[col].std(),
                'min': df[col].min(),
                'max': df[col].max(),
                'q25': df[col].quantile(0.25),
                'q75': df[col].quantile(0.75)
            }
        
        return DataProfile(
            num_rows=num_rows,
            num_columns=num_columns,
            column_types=column_types,
            missing_values=missing_values,
            duplicates=duplicates,
            numeric_stats=numeric_stats
        )
    
    @staticmethod
    def detect_outliers(
        df: pd.DataFrame,
        column: str,
        method: str = 'iqr',
        threshold: float = 1.5
    ) -> List[int]:
        """
        Detect outliers in a numeric column.
        
        Args:
            df: DataFrame
            column: Column name
            method: 'iqr' or 'zscore'
            threshold: IQR multiplier or Z-score threshold
            
        Returns:
            List of row indices with outliers
        """
        if method == 'iqr':
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)]
        
        elif method == 'zscore':
            z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
            outliers = df[z_scores > threshold]
        
        else:
            raise ValueError(f"Unknown method: {method}")
        
        return outliers.index.tolist()
    
    @staticmethod
    def find_duplicates(df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Find duplicate rows.
        
        Args:
            df: DataFrame
            subset: Columns to consider for duplicates (None = all columns)
            
        Returns:
            DataFrame containing duplicate rows
        """
        return df[df.duplicated(subset=subset, keep=False)]
    
    @staticmethod
    def check_missing_values(df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate percentage of missing values per column.
        
        Returns:
            Dictionary mapping column names to missing percentage
        """
        total_rows = len(df)
        missing_pct = {}
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            missing_pct[col] = (missing_count / total_rows) * 100
        
        return missing_pct
    
    @staticmethod
    def infer_data_types(df: pd.DataFrame) -> Dict[str, str]:
        """
        Infer semantic data types beyond pandas dtypes.
        
        Returns:
            Dictionary mapping columns to inferred types:
            'id', 'category', 'numeric', 'datetime', 'binary', 'text'
        """
        inferred_types = {}
        
        for col in df.columns:
            # Check for ID columns
            if 'id' in col.lower() or df[col].is_unique:
                inferred_types[col] = 'id'
            
            # Check for binary (0/1 or True/False)
            elif set(df[col].dropna().unique()).issubset({0, 1, True, False}):
                inferred_types[col] = 'binary'
            
            # Check for categorical
            elif df[col].nunique() < 20 and df[col].dtype == 'object':
                inferred_types[col] = 'category'
            
            # Check for datetime
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                inferred_types[col] = 'datetime'
            
            # Check for numeric
            elif pd.api.types.is_numeric_dtype(df[col]):
                inferred_types[col] = 'numeric'
            
            # Default to text
            else:
                inferred_types[col] = 'text'
        
        return inferred_types
```

### 4. Solver Code Generation

**PuLP Template**:
```python
# tools/solver_templates.py

class SolverTemplates:
    """
    Code generation templates for different solvers.
    """
    
    @staticmethod
    def generate_pulp_lp(model_spec: Dict, data_path: str) -> str:
        """
        Generate complete PuLP Linear Programming code.
        
        Args:
            model_spec: Mathematical formulation
            data_path: Path to cleaned data CSV
            
        Returns:
            Python code as string
        """
        sets = model_spec['sets']
        params = model_spec['parameters']
        variables = model_spec['variables']
        objective = model_spec['objective']
        constraints = model_spec['constraints']
        
        code = f'''#!/usr/bin/env python3
"""
Auto-generated optimization model using PuLP.
Generated on: {datetime.now().isoformat()}

Problem: {model_spec.get('description', 'Optimization Problem')}
"""

import pulp
import pandas as pd
from pathlib import Path

# Load data
data = pd.read_csv("{data_path}")

# Create optimization problem
prob = pulp.LpProblem("{model_spec.get('name', 'OptimizationModel')}", pulp.{objective['sense']})

# Define sets
'''
        
        # Add sets
        for set_name, set_def in sets.items():
            code += f"{set_name} = {set_def['description']}\n"
        
        code += "\n# Define parameters\n"
        for param_name, param_def in params.items():
            code += f"# {param_def['description']}\n"
            code += f"{param_name} = {param_def['source']}\n"
        
        code += "\n# Define decision variables\n"
        for var_name, var_def in variables.items():
            var_type = var_def['type']
            lb = var_def.get('lower_bound', 0)
            ub = var_def.get('upper_bound', None)
            
            if var_type == 'binary':
                code += f"{var_name} = pulp.LpVariable.dicts('{var_name}', {var_def['indices']}, cat='Binary')\n"
            elif var_type == 'integer':
                code += f"{var_name} = pulp.LpVariable.dicts('{var_name}', {var_def['indices']}, lowBound={lb}, cat='Integer')\n"
            else:  # continuous
                ub_str = f", upBound={ub}" if ub else ""
                code += f"{var_name} = pulp.LpVariable.dicts('{var_name}', {var_def['indices']}, lowBound={lb}{ub_str})\n"
        
        code += f"\n# Define objective function\n"
        code += f"prob += {objective['expression']}, '{objective['description']}'\n"
        
        code += "\n# Define constraints\n"
        for i, constraint in enumerate(constraints):
            code += f"# {constraint['description']}\n"
            code += f"prob += {constraint['expression']}, 'constraint_{i}'\n"
        
        code += '''
# Solve
print("Solving...")
solver = pulp.PULP_CBC_CMD(msg=1)
prob.solve(solver)

# Display results
print(f"\\nStatus: {pulp.LpStatus[prob.status]}")
print(f"Objective value: {pulp.value(prob.objective):.2f}")

# Export results
results = []
for v in prob.variables():
    if v.varValue > 0:  # Only non-zero values
        results.append({
            'Variable': v.name,
            'Value': v.varValue
        })

results_df = pd.DataFrame(results)
results_df.to_csv("solution.csv", index=False)
print(f"\\nSolution saved to solution.csv")
print(f"\\nFirst 10 results:")
print(results_df.head(10))
'''
        
        return code
    
    @staticmethod
    def generate_ortools_vrp(model_spec: Dict, data_path: str) -> str:
        """Generate OR-Tools Vehicle Routing Problem code."""
        # Implementation for VRP
        pass
    
    @staticmethod
    def generate_cvxpy_portfolio(model_spec: Dict, data_path: str) -> str:
        """Generate CVXPY portfolio optimization code."""
        # Implementation for portfolio optimization
        pass
```

### 5. Excel Workbook Generation

```python
# tools/excel_generator.py

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
import pandas as pd

class ExcelGenerator:
    """
    Generate Excel workbooks with Solver setup.
    
    Creates:
    - Input data tabs
    - Decision variable tables
    - Objective cell
    - Constraint cells
    - Instructions sheet
    """
    
    def __init__(self):
        self.wb = Workbook()
        self.wb.remove(self.wb.active)  # Remove default sheet
    
    def create_workbook(self, model_spec: Dict, data: Dict[str, pd.DataFrame]) -> Workbook:
        """
        Create complete Excel workbook with Solver setup.
        
        Args:
            model_spec: Mathematical formulation
            data: Cleaned data as DataFrames
            
        Returns:
            Workbook ready for Solver
        """
        # Create sheets
        self._create_instructions_sheet(model_spec)
        self._create_data_sheets(data)
        self._create_decision_variables_sheet(model_spec)
        self._create_objective_sheet(model_spec)
        self._create_constraints_sheet(model_spec)
        
        return self.wb
    
    def _create_instructions_sheet(self, model_spec: Dict):
        """Create instructions for using Excel Solver."""
        ws = self.wb.create_sheet("Instructions", 0)
        
        instructions = [
            ["Optimization Model - Solver Setup Instructions", ""],
            ["", ""],
            ["Problem Description:", model_spec.get('description', 'N/A')],
            ["", ""],
            ["STEP 1: Review the Data", ""],
            ["  - Check the 'Data' tabs for input parameters", ""],
            ["  - Verify all values are correct", ""],
            ["", ""],
            ["STEP 2: Open Solver", ""],
            ["  - Go to Data tab → Solver (if not visible, enable in Add-ins)", ""],
            ["", ""],
            ["STEP 3: Configure Solver", ""],
            [f"  - Set Objective: {model_spec['objective']['cell']}", ""],
            [f"  - To: {model_spec['objective']['sense']}", ""],
            [f"  - By Changing Variable Cells: {model_spec['variables']['range']}", ""],
            ["  - Subject to Constraints: (see Constraints sheet for formulas)", ""],
            ["", ""],
            ["STEP 4: Solver Options", ""],
            ["  - Select solving method: Simplex LP (for linear) or GRG Nonlinear", ""],
            ["  - Click Solve", ""],
            ["", ""],
            ["STEP 5: Review Results", ""],
            ["  - Check DecisionVariables sheet for optimal solution", ""],
            ["  - Review Objective sheet for total cost/profit", ""],
            ["", ""],
            ["For questions, see model documentation", ""]
        ]
        
        # Write instructions
        for row_idx, (instruction, value) in enumerate(instructions, start=1):
            ws.cell(row=row_idx, column=1, value=instruction)
            ws.cell(row=row_idx, column=2, value=value)
        
        # Format header
        ws['A1'].font = Font(bold=True, size=14)
        ws['A1'].fill = PatternFill(start_color="4472C4", fill_type="solid")
        ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
        
        ws.column_dimensions['A'].width = 60
        ws.column_dimensions['B'].width = 30
    
    def _create_data_sheets(self, data: Dict[str, pd.DataFrame]):
        """Create sheets for input data."""
        for sheet_name, df in data.items():
            ws = self.wb.create_sheet(f"Data_{sheet_name}")
            
            # Write DataFrame
            for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
                for c_idx, value in enumerate(row, 1):
                    cell = ws.cell(row=r_idx, column=c_idx, value=value)
                    
                    # Format header
                    if r_idx == 1:
                        cell.font = Font(bold=True)
                        cell.fill = PatternFill(start_color="D9E1F2", fill_type="solid")
                        cell.alignment = Alignment(horizontal="center")
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)
    
    def _create_decision_variables_sheet(self, model_spec: Dict):
        """Create sheet for decision variables."""
        ws = self.wb.create_sheet("DecisionVariables")
        
        # Headers
        ws['A1'] = "Decision Variables"
        ws['A1'].font = Font(bold=True, size=12)
        
        # Variable table structure based on model_spec
        variables = model_spec['variables']
        
        # Example: 2D variable table (e.g., employee x shift assignment)
        if 'table_structure' in variables:
            structure = variables['table_structure']
            row_labels = structure['rows']
            col_labels = structure['cols']
            
            # Column headers
            for col_idx, label in enumerate(col_labels, start=2):
                ws.cell(row=2, column=col_idx, value=label).font = Font(bold=True)
            
            # Row headers and cells
            for row_idx, label in enumerate(row_labels, start=3):
                ws.cell(row=row_idx, column=1, value=label).font = Font(bold=True)
                
                # Decision variable cells (initially empty, Solver will fill)
                for col_idx in range(2, len(col_labels) + 2):
                    cell = ws.cell(row=row_idx, column=col_idx, value=0)
                    cell.number_format = '0.00'
    
    def _create_objective_sheet(self, model_spec: Dict):
        """Create sheet with objective function calculation."""
        ws = self.wb.create_sheet("Objective")
        
        ws['A1'] = "Objective Function"
        ws['A1'].font = Font(bold=True, size=12)
        
        objective = model_spec['objective']
        
        ws['A3'] = objective['description']
        ws['B3'] = "Formula"
        ws['C3'] = "Value"
        
        ws['A4'] = "Total Cost/Profit:"
        ws['B4'] = objective['formula']  # Excel formula
        ws['C4'] = f"={objective['cell']}"  # Reference to calculated value
        
        ws['C4'].font = Font(bold=True, size=14)
        ws['C4'].number_format = '"$"#,##0.00'
    
    def _create_constraints_sheet(self, model_spec: Dict):
        """Create sheet with all constraints."""
        ws = self.wb.create_sheet("Constraints")
        
        ws['A1'] = "Constraints"
        ws['A1'].font = Font(bold=True, size=12)
        
        # Headers
        headers = ["Constraint", "Description", "Formula", "Comparison", "Limit"]
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=2, column=col_idx, value=header)
            cell.font = Font(bold=True)
        
        # Add constraints
        constraints = model_spec['constraints']
        for row_idx, constraint in enumerate(constraints, start=3):
            ws.cell(row=row_idx, column=1, value=f"C{row_idx-2}")
            ws.cell(row=row_idx, column=2, value=constraint['description'])
            ws.cell(row=row_idx, column=3, value=constraint['lhs_formula'])
            ws.cell(row=row_idx, column=4, value=constraint['comparison'])
            ws.cell(row=row_idx, column=5, value=constraint['rhs'])
```

---

## Usage Examples

### Example 1: Shift Scheduling

```bash
$ python main.py

> I need to create employee shift schedules for next month.
> I have 50 employees and 120 shifts to fill.
> File: workspace/input/employees_shifts.xlsx

[Copilot processes through stages 0-6]

> Solution generated:
> - Total cost: PKR 245,000
> - All shifts filled
> - Fair distribution achieved
> - Files: workspace/output/optimal_schedule.xlsx
```

### Example 2: Portfolio Optimization

```bash
$ python main.py

> Help me optimize my investment portfolio.
> I have 20 stocks, want to maximize return while limiting risk.
> File: workspace/input/stock_returns.csv

[Copilot analyzes]

> This is a Quadratic Programming problem (portfolio optimization).
> I'll use mean-variance optimization.
> 
> Assumptions:
> - Risk measured as portfolio variance
> - Using historical returns to estimate future performance
> - No transaction costs included
>
> Continue? (yes/no)
```

### Example 3: Vehicle Routing

```bash
$ python main.py

> I need to optimize delivery routes for 5 trucks visiting 50 locations.
> Minimize total distance while meeting time windows.
> Files: workspace/input/locations.csv, workspace/input/time_windows.csv

[Copilot processes]

> This is a Vehicle Routing Problem with Time Windows (VRPTW).
> Problem size: 50 locations, 5 vehicles
> Recommended solver: OR-Tools routing library
>
> Generating Python solution...
> workspace/output/route_optimizer.py
```

---

## Configuration

### Environment Variables (`.env`)

```bash
# Anthropic API
ANTHROPIC_API_KEY=your_api_key_here

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE=workspace/logs/copilot.log

# RAG System
VECTOR_DB_PATH=memory/knowledge_base/chromadb
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Solver Preferences
DEFAULT_SOLVER=pulp  # pulp, ortools, cvxpy, excel
SOLVER_TIME_LIMIT=300  # seconds
SOLVER_GAP_TOLERANCE=0.01  # 1% optimality gap

# User Preferences
DEFAULT_DELIVERABLE=python  # python, excel, both
AUTO_SOLVE=false  # If true, automatically run solver
ASSUMPTION_MODE=auto  # auto, ask_always, use_defaults
```

### Settings (`config/settings.py`)

```python
from pathlib import Path
from typing import Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Global configuration settings."""
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    WORKSPACE_DIR = BASE_DIR / "workspace"
    INPUT_DIR = WORKSPACE_DIR / "input"
    OUTPUT_DIR = WORKSPACE_DIR / "output"
    TEMP_DIR = WORKSPACE_DIR / "temp"
    SESSIONS_DIR = WORKSPACE_DIR / "sessions"
    LOGS_DIR = WORKSPACE_DIR / "logs"
    
    # API Configuration
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    CLAUDE_MODEL = "claude-sonnet-4-20250514"
    
    # Agent Configuration
    AGENT_TEMPERATURE = 0.0  # Deterministic responses
    AGENT_MAX_TOKENS = 4000
    
    # RAG Configuration
    VECTOR_DB_PATH = BASE_DIR / os.getenv("VECTOR_DB_PATH", "memory/knowledge_base/chromadb")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    RAG_TOP_K = 3  # Number of similar problems to retrieve
    
    # Solver Configuration
    DEFAULT_SOLVER = os.getenv("DEFAULT_SOLVER", "pulp")
    SOLVER_TIME_LIMIT = int(os.getenv("SOLVER_TIME_LIMIT", 300))
    SOLVER_GAP_TOLERANCE = float(os.getenv("SOLVER_GAP_TOLERANCE", 0.01))
    
    # User Interaction
    DEFAULT_DELIVERABLE = os.getenv("DEFAULT_DELIVERABLE", "python")
    AUTO_SOLVE = os.getenv("AUTO_SOLVE", "false").lower() == "true"
    ASSUMPTION_MODE = os.getenv("ASSUMPTION_MODE", "auto")
    MAX_USER_QUESTIONS = 3  # Maximum questions to ask in one turn
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = LOGS_DIR / os.getenv("LOG_FILE", "copilot.log")
    
    @classmethod
    def ensure_directories(cls):
        """Create necessary directories if they don't exist."""
        for dir_path in [
            cls.WORKSPACE_DIR,
            cls.INPUT_DIR,
            cls.OUTPUT_DIR,
            cls.TEMP_DIR,
            cls.SESSIONS_DIR,
            cls.LOGS_DIR,
            cls.VECTOR_DB_PATH
        ]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def validate(cls):
        """Validate critical settings."""
        if not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not set in environment")
        
        if cls.DEFAULT_SOLVER not in ['pulp', 'ortools', 'cvxpy', 'excel']:
            raise ValueError(f"Invalid DEFAULT_SOLVER: {cls.DEFAULT_SOLVER}")
```

---

## Dependencies (`requirements.txt`)

```
# Core AI
anthropic>=0.40.0

# Data Processing
pandas>=2.2.0
numpy>=1.26.0
openpyxl>=3.1.2
PyPDF2>=3.0.1
xlrd>=2.0.1  # For reading .xls files

# Optimization Solvers
pulp>=2.8.0
ortools>=9.8.3296
cvxpy>=1.4.2

# Vector Database for RAG
chromadb>=0.4.22
sentence-transformers>=2.3.1

# Utilities
python-dotenv>=1.0.1
pyyaml>=6.0.1
click>=8.1.7  # CLI framework
rich>=13.7.0  # Terminal formatting
tabulate>=0.9.0  # Table formatting

# Testing
pytest>=8.0.0
pytest-cov>=4.1.0
pytest-mock>=3.12.0

# Code Quality
black>=24.1.1  # Code formatter
flake8>=7.0.0  # Linter
mypy>=1.8.0  # Type checker
isort>=5.13.2  # Import sorter

# Optional: For advanced features
scipy>=1.12.0  # Scientific computing
matplotlib>=3.8.2  # Plotting (for visualizations)
seaborn>=0.13.1  # Statistical visualizations
```

---

## Main Entry Point (`main.py`)

```python
#!/usr/bin/env python3
"""
Optimization Copilot - Main Entry Point

A conversational AI system that transforms business optimization problems
into solved mathematical models.

Usage:
    python main.py              # Interactive mode
    python main.py --test       # Run with test data
    python main.py --session ID # Resume previous session
"""

import sys
from pathlib import Path
import click
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import Settings
from agents.orchestrator import OrchestratorAgent
from memory.state_manager import ProjectState
from utils.logger import setup_logging, get_logger
from utils.exceptions import CopilotError

console = Console()
logger = get_logger(__name__)


class OptimizationCopilot:
    """Main application class."""
    
    def __init__(self, session_id: str = None):
        """
        Initialize copilot.
        
        Args:
            session_id: Resume existing session (None = new session)
        """
        Settings.ensure_directories()
        setup_logging()
        
        self.orchestrator = OrchestratorAgent(api_key=Settings.ANTHROPIC_API_KEY)
        
        if session_id:
            self.state = ProjectState.load(session_id)
            logger.info(f"Resumed session: {session_id}")
        else:
            from datetime import datetime
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.state = ProjectState(
                session_id=session_id,
                created_at=datetime.now().isoformat(),
                current_stage=0
            )
            logger.info(f"Started new session: {session_id}")
    
    def welcome(self):
        """Display welcome message."""
        welcome_text = """
# Optimization Copilot

Welcome! I can help you solve **any optimization problem**:
- **Scheduling**: Employees, production, appointments
- **Routing**: Vehicle routes, delivery optimization
- **Assignment**: Resource allocation, task assignment
- **Portfolio**: Investment optimization, risk management
- **And more**: Blending, facility location, production planning

Just describe your problem and upload your data files to `workspace/input/`

Type 'help' for commands, 'exit' to quit.
        """
        console.print(Panel(Markdown(welcome_text), title="Welcome", border_style="blue"))
    
    def run_interactive(self):
        """Run interactive terminal session."""
        self.welcome()
        
        while True:
            try:
                # Get user input
                console.print("\n[bold cyan]You:[/bold cyan]", end=" ")
                user_input = input().strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ['exit', 'quit', 'q']:
                    console.print("[yellow]Goodbye! Session saved.[/yellow]")
                    self.state.save()
                    break
                
                if user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                if user_input.lower() == 'status':
                    self.show_status()
                    continue
                
                # Process user message
                console.print("\n[bold green]Copilot:[/bold green]")
                with console.status("[bold green]Thinking...", spinner="dots"):
                    response = self.orchestrator.process({
                        "user_message": user_input,
                        "project_state": self.state,
                        "workspace": str(Settings.INPUT_DIR)
                    })
                
                # Display response
                self.display_response(response)
                
                # Update state
                if response.get('next_stage_ready'):
                    self.state.update_stage(
                        response['current_stage'],
                        response.get('outputs', {})
                    )
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
            except CopilotError as e:
                console.print(f"[bold red]Error:[/bold red] {e}")
                logger.error(f"Copilot error: {e}")
            except Exception as e:
                console.print(f"[bold red]Unexpected error:[/bold red] {e}")
                logger.exception("Unexpected error in main loop")
    
    def display_response(self, response: dict):
        """Format and display agent response."""
        # Main message
        if 'message' in response:
            console.print(response['message'])
        
        # Assumptions made
        if response.get('assumptions'):
            console.print("\n[yellow]Assumptions made:[/yellow]")
            for assumption in response['assumptions']:
                console.print(f"  • {assumption}")
        
        # Questions for user
        if response.get('user_questions'):
            console.print("\n[cyan]I need clarification:[/cyan]")
            for i, question in enumerate(response['user_questions'], 1):
                console.print(f"{i}. {question}")
        
        # Progress indicator
        if 'current_stage' in response:
            stage_names = [
                "Intake", "Clarification", "Data Engineering",
                "Model Selection", "Formulation", "Building", "Solving"
            ]
            stage = response['current_stage']
            if stage < len(stage_names):
                console.print(f"\n[dim]Stage {stage}: {stage_names[stage]}[/dim]")
    
    def show_help(self):
        """Display help information."""
        help_text = """
## Available Commands

- **help** - Show this help message
- **status** - Show current project status
- **exit** - Save and exit

## Workflow

1. Describe your optimization problem
2. Upload data files to `workspace/input/`
3. Answer clarification questions (if needed)
4. Review and approve the solution approach
5. Get your optimized solution!

## Tips

- Be specific about what you want to optimize
- Upload all relevant data files before starting
- You can modify and re-run solutions easily
        """
        console.print(Panel(Markdown(help_text), title="Help", border_style="cyan"))
    
    def show_status(self):
        """Display current project status."""
        from rich.table import Table
        
        table = Table(title="Project Status")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("Session ID", self.state.session_id)
        table.add_row("Current Stage", f"{self.state.current_stage}/6")
        table.add_row("Created", self.state.created_at)
        
        if self.state.modeling_brief:
            table.add_row("Problem Type", 
                         self.state.modeling_brief.get('problem_type', 'Unknown'))
        
        if self.state.assumptions:
            table.add_row("Assumptions", str(len(self.state.assumptions)))
        
        console.print(table)


@click.command()
@click.option('--session', '-s', help='Resume session by ID')
@click.option('--test', is_flag=True, help='Run with test data')
def main(session, test):
    """
    Optimization Copilot - Convert any business problem to optimized solution.
    """
    try:
        if test:
            # Run test mode
            from scripts.run_tests import run_sample_problem
            run_sample_problem()
        else:
            # Interactive mode
            copilot = OptimizationCopilot(session_id=session)
            copilot.run_interactive()
    
    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {e}")
        logger.exception("Fatal error")
        sys.exit(1)


if __name__ == "__main__":
    main()
```

---

## Next Steps for Development

### Phase 1: Foundation (Week 1-2)
1. ✅ Set up project structure
2. ✅ Implement base agent class
3. ✅ Create file handler and data analyzer tools
4. ✅ Set up logging and error handling
5. ✅ Implement state management

### Phase 2: Core Agents (Week 3-4)
1. Implement Orchestrator Agent
2. Implement Intake Agent (Stage 0)
3. Implement Clarification Agent (Stage 1)
4. Write unit tests for each agent

### Phase 3: Data & Modeling (Week 5-6)
1. Implement Data Engineer Agent (Stage 2)
2. Implement Model Selector Agent (Stage 3)
3. Implement Formulation Agent (Stage 4)
4. Add integration tests

### Phase 4: Solution Generation (Week 7-8)
1. Implement Solver Agent (Stage 5-6)
2. Create code generation templates (PuLP, OR-Tools, CVXPY)
3. Create Excel generation functionality
4. End-to-end testing

### Phase 5: RAG & Polish (Week 9-10)
1. Set up ChromaDB vector store
2. Implement knowledge base storage/retrieval
3. Add sample problems to knowledge base
4. UI/UX improvements in terminal interface
5. Documentation and examples

---

## Contributing Guidelines

### Code Review Checklist
- [ ] Follows PEP 8 style guide
- [ ] Type hints included
- [ ] Docstrings present and complete
- [ ] Unit tests written and passing
- [ ] No hardcoded values (use config)
- [ ] Error handling implemented
- [ ] Logging added at appropriate levels
- [ ] No sensitive data in code

### Pull Request Process
1. Create feature branch from `main`
2. Implement changes with tests
3. Run full test suite: `python scripts/run_tests.py`
4. Run code formatters: `black .` and `isort .`
5. Update documentation if needed
6. Submit PR with description and test results

---

## License

MIT License - See LICENSE file for details

---

## Support

For questions or issues:
1. Check documentation in `/docs`
2. Review example problems in `/scripts/sample_problems`
3. Open an issue on GitHub
4. Contact: optimization-copilot@example.com

---

**Ready to build!** This README provides everything needed to start development with GitHub Copilot or any AI coding assistant.
