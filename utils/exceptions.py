"""Custom exception classes for the optimization copilot."""


class OptimizationCopilotError(Exception):
    """Base exception for all copilot errors."""
    pass


class DataValidationError(OptimizationCopilotError):
    """Raised when data validation fails."""
    pass


class FileParsingError(OptimizationCopilotError):
    """Raised when file parsing fails."""
    pass


class ModelInfeasibleError(OptimizationCopilotError):
    """Raised when the optimization model is infeasible."""
    pass


class SolverError(OptimizationCopilotError):
    """Raised when solver execution fails."""
    pass


class ConfigurationError(OptimizationCopilotError):
    """Raised when configuration is invalid."""
    pass


class AgentError(OptimizationCopilotError):
    """Raised when an agent encounters an error."""
    pass


class APIError(OptimizationCopilotError):
    """Raised when API calls fail."""
    pass


class StateError(OptimizationCopilotError):
    """Raised when state management fails."""
    pass
