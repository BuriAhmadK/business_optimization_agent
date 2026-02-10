# Quick Start Guide

## Setup

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

# Install requirements
pip install -r requirements.txt
```

### 2. Configure API Key

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your Gemini API key
# Get API key from: https://makersuite.google.com/app/apikey
```

Edit `.env` file:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 3. Generate Sample Data (Optional)

```bash
python scripts/generate_sample_data.py
```

This creates a sample shift scheduling problem in `workspace/input/`.

## Running the Copilot

### Start the CLI

```bash
python main.py
```

### Example Usage

```
👤 You: I need help scheduling employees for shifts. I have a file with employee availability.

🤖 Agent: [Analyzes your problem and files]

👤 You: The main goal is to minimize total cost while ensuring all shifts are covered.

🤖 Agent: [Clarifies requirements and builds optimization model]
```

### Commands

- `help` - Show available commands
- `status` - View current session progress
- `files` - List files in input directory
- `clear` - Start new session
- `quit` - Exit (saves session)

## Project Structure

```
optimization-copilot/
├── main.py                  # Start here
├── config/                  # Configuration
├── agents/                  # AI agents (orchestrator, intake, etc.)
├── tools/                   # Utilities (file handlers, generators)
├── memory/                  # State management
├── utils/                   # Helpers (logging, validation)
├── workspace/               # Your working directory
│   ├── input/              # Put your data files here
│   ├── output/             # Generated solutions appear here
│   └── sessions/           # Session history
└── requirements.txt        # Dependencies
```

## Workflow Stages

The copilot guides you through 6 stages automatically:

1. **Stage 0 - Intake**: Analyze your files and understand the problem
2. **Stage 1 - Clarification**: Define objectives and constraints
3. **Stage 2 - Data Engineering**: Clean and prepare data
4. **Stage 3 - Model Selection**: Choose the right optimization approach
5. **Stage 4 - Formulation**: Create mathematical model
6. **Stage 5 - Solver**: Generate solution (Excel or Python code)

## Tips

- Be specific about your optimization goal (minimize cost, maximize profit, etc.)
- Provide clear constraints (must cover all shifts, max hours per person, etc.)
- Put data files in `workspace/input/` directory
- Check `workspace/output/` for generated solutions
- Sessions are automatically saved - you can resume later

## Example Problems You Can Solve

- **Employee Scheduling**: Assign workers to shifts
- **Vehicle Routing**: Optimize delivery routes
- **Portfolio Optimization**: Allocate investment funds
- **Production Planning**: Schedule manufacturing
- **Resource Allocation**: Distribute resources efficiently
- **Facility Location**: Choose optimal warehouse locations

## Troubleshooting

### "GEMINI_API_KEY not configured"
- Make sure you created `.env` file
- Add your API key from Google AI Studio
- Don't commit `.env` to git (it's in .gitignore)

### Import Errors
- Make sure you installed all requirements: `pip install -r requirements.txt`
- Check that virtual environment is activated

### File Not Found
- Put your data files in `workspace/input/`
- Use the `files` command to see what's available

## Getting Help

The copilot is designed to be conversational. If you're stuck:

1. Type `help` to see commands
2. Type `status` to see where you are in the process
3. Just describe your problem in natural language
4. The agent will ask clarifying questions if needed

## What Gets Generated

Depending on your preferences and problem size, you'll get:

- **Excel Workbook**: With data, variables, objective, constraints, and Solver setup
- **Python Code**: Complete optimization script using PuLP, OR-Tools, or CVXPY
- **Documentation**: Model explanation and usage instructions
- **Solution Results**: Optimal values and sensitivity analysis

## Next Steps

1. Start with the sample data to learn how it works
2. Try your own optimization problem
3. The agent will guide you through the entire process
4. Review generated artifacts in `workspace/output/`

Happy optimizing! 🎯
