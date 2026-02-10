"""Data and model validation utilities."""

from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np
from utils.exceptions import DataValidationError


def validate_dataframe(
    df: pd.DataFrame,
    required_columns: Optional[List[str]] = None,
    allow_missing: bool = False
) -> Dict[str, Any]:
    """
    Validate a pandas DataFrame.
    
    Args:
        df: DataFrame to validate
        required_columns: List of column names that must be present
        allow_missing: Whether to allow missing values
        
    Returns:
        Dict with validation results:
            - valid: bool
            - issues: List[str]
            - warnings: List[str]
            
    Raises:
        DataValidationError: If validation fails critically
    """
    issues = []
    warnings = []
    
    # Check if DataFrame is empty
    if df.empty:
        issues.append("DataFrame is empty")
    
    # Check required columns
    if required_columns:
        missing_cols = set(required_columns) - set(df.columns)
        if missing_cols:
            issues.append(f"Missing required columns: {missing_cols}")
    
    # Check for missing values
    if not allow_missing:
        null_counts = df.isnull().sum()
        if null_counts.any():
            cols_with_nulls = null_counts[null_counts > 0].to_dict()
            warnings.append(f"Columns with missing values: {cols_with_nulls}")
    
    # Check for duplicate rows
    if df.duplicated().any():
        dup_count = df.duplicated().sum()
        warnings.append(f"Found {dup_count} duplicate rows")
    
    is_valid = len(issues) == 0
    
    return {
        "valid": is_valid,
        "issues": issues,
        "warnings": warnings
    }


def validate_numeric_range(
    values: pd.Series,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
    allow_negative: bool = True
) -> Dict[str, Any]:
    """
    Validate numeric values are within expected range.
    
    Args:
        values: Series of numeric values
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        allow_negative: Whether negative values are allowed
        
    Returns:
        Dict with validation results
    """
    issues = []
    warnings = []
    
    # Check for non-numeric values
    if not pd.api.types.is_numeric_dtype(values):
        issues.append(f"Values are not numeric: {values.dtype}")
        return {"valid": False, "issues": issues, "warnings": warnings}
    
    # Check negative values
    if not allow_negative and (values < 0).any():
        neg_count = (values < 0).sum()
        issues.append(f"Found {neg_count} negative values (not allowed)")
    
    # Check minimum
    if min_val is not None and (values < min_val).any():
        below_min = (values < min_val).sum()
        issues.append(f"Found {below_min} values below minimum {min_val}")
    
    # Check maximum
    if max_val is not None and (values > max_val).any():
        above_max = (values > max_val).sum()
        issues.append(f"Found {above_max} values above maximum {max_val}")
    
    # Check for outliers (3 standard deviations)
    if len(values) > 10:  # Only check if enough data
        mean = values.mean()
        std = values.std()
        outliers = ((values - mean).abs() > 3 * std).sum()
        if outliers > 0:
            warnings.append(f"Found {outliers} potential outliers (>3σ from mean)")
    
    is_valid = len(issues) == 0
    
    return {
        "valid": is_valid,
        "issues": issues,
        "warnings": warnings
    }


def validate_model_formulation(model_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate a mathematical model formulation.
    
    Args:
        model_spec: Dictionary containing model specification with keys:
            - sets: Dict of index sets
            - parameters: Dict of parameters
            - variables: Dict of decision variables
            - objective: Objective function specification
            - constraints: List of constraint specifications
            
    Returns:
        Dict with validation results
    """
    issues = []
    warnings = []
    
    # Check required keys
    required_keys = ["sets", "parameters", "variables", "objective", "constraints"]
    missing_keys = [k for k in required_keys if k not in model_spec]
    if missing_keys:
        issues.append(f"Missing required keys: {missing_keys}")
        return {"valid": False, "issues": issues, "warnings": warnings}
    
    # Validate sets
    if not model_spec["sets"]:
        issues.append("No index sets defined")
    
    # Validate variables
    if not model_spec["variables"]:
        issues.append("No decision variables defined")
    else:
        for var_name, var_spec in model_spec["variables"].items():
            if "domain" not in var_spec:
                warnings.append(f"Variable {var_name} missing domain specification")
    
    # Validate objective
    obj = model_spec["objective"]
    if "sense" not in obj:
        issues.append("Objective function missing sense (minimize/maximize)")
    elif obj["sense"] not in ["minimize", "maximize"]:
        issues.append(f"Invalid objective sense: {obj['sense']}")
    
    if "expression" not in obj:
        issues.append("Objective function missing expression")
    
    # Validate constraints
    if not model_spec["constraints"]:
        warnings.append("No constraints defined (model may be unbounded)")
    else:
        for i, constraint in enumerate(model_spec["constraints"]):
            if "expression" not in constraint:
                issues.append(f"Constraint {i} missing expression")
    
    is_valid = len(issues) == 0
    
    return {
        "valid": is_valid,
        "issues": issues,
        "warnings": warnings
    }


def detect_data_quality_issues(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Comprehensive data quality analysis.
    
    Args:
        df: DataFrame to analyze
        
    Returns:
        Dict with quality metrics and issues
    """
    report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "completeness": {},
        "duplicates": {},
        "outliers": {},
        "data_types": {},
        "summary": []
    }
    
    # Completeness
    null_counts = df.isnull().sum()
    report["completeness"] = {
        col: {
            "missing": int(count),
            "missing_pct": round(count / len(df) * 100, 2)
        }
        for col, count in null_counts.items() if count > 0
    }
    
    # Duplicates
    dup_count = df.duplicated().sum()
    report["duplicates"] = {
        "count": int(dup_count),
        "percentage": round(dup_count / len(df) * 100, 2) if len(df) > 0 else 0
    }
    
    # Data types
    report["data_types"] = {
        col: str(dtype) for col, dtype in df.dtypes.items()
    }
    
    # Outliers (for numeric columns)
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if len(df[col].dropna()) > 10:
            q1 = df[col].quantile(0.25)
            q3 = df[col].quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            outlier_count = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            if outlier_count > 0:
                report["outliers"][col] = {
                    "count": int(outlier_count),
                    "percentage": round(outlier_count / len(df[col].dropna()) * 100, 2)
                }
    
    # Generate summary
    if report["completeness"]:
        report["summary"].append(
            f"Missing data in {len(report['completeness'])} columns"
        )
    if dup_count > 0:
        report["summary"].append(f"{dup_count} duplicate rows found")
    if report["outliers"]:
        report["summary"].append(
            f"Outliers detected in {len(report['outliers'])} columns"
        )
    if not report["summary"]:
        report["summary"].append("Data quality looks good")
    
    return report
