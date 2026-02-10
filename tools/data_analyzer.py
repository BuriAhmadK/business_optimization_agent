"""Data analyzer - Data profiling and quality analysis."""

import pandas as pd
import numpy as np
from typing import Dict, Any, List
from utils.logger import get_logger
from utils.validators import detect_data_quality_issues


logger = get_logger(__name__)


class DataAnalyzer:
    """
    Data profiling and quality analysis utilities.
    """
    
    @staticmethod
    def profile_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive profile of a DataFrame.
        
        Args:
            df: DataFrame to profile
            
        Returns:
            Dictionary with profiling information
        """
        profile = {
            "shape": {
                "rows": len(df),
                "columns": len(df.columns)
            },
            "columns": {},
            "quality": detect_data_quality_issues(df)
        }
        
        # Profile each column
        for col in df.columns:
            col_profile = DataAnalyzer._profile_column(df[col])
            profile["columns"][col] = col_profile
        
        logger.info(f"Profiled DataFrame with {len(df)} rows and {len(df.columns)} columns")
        return profile
    
    @staticmethod
    def _profile_column(series: pd.Series) -> Dict[str, Any]:
        """Profile a single column."""
        col_profile = {
            "dtype": str(series.dtype),
            "null_count": int(series.isnull().sum()),
            "null_percentage": round(series.isnull().sum() / len(series) * 100, 2),
            "unique_count": int(series.nunique()),
            "unique_percentage": round(series.nunique() / len(series) * 100, 2)
        }
        
        # Add statistics for numeric columns
        if pd.api.types.is_numeric_dtype(series):
            col_profile["statistics"] = {
                "min": float(series.min()) if not series.empty else None,
                "max": float(series.max()) if not series.empty else None,
                "mean": float(series.mean()) if not series.empty else None,
                "median": float(series.median()) if not series.empty else None,
                "std": float(series.std()) if not series.empty else None
            }
        
        # Add sample values
        col_profile["sample_values"] = series.dropna().head(5).tolist()
        
        return col_profile
    
    @staticmethod
    def detect_relationships(
        df1: pd.DataFrame,
        df2: pd.DataFrame
    ) -> List[Dict[str, Any]]:
        """
        Detect potential relationships between two DataFrames.
        
        Args:
            df1: First DataFrame
            df2: Second DataFrame
            
        Returns:
            List of detected relationships
        """
        relationships = []
        
        # Find columns with matching names
        common_cols = set(df1.columns) & set(df2.columns)
        
        for col in common_cols:
            # Check if values overlap (potential foreign key)
            overlap = set(df1[col].dropna()) & set(df2[col].dropna())
            overlap_pct = len(overlap) / max(
                len(set(df1[col].dropna())),
                len(set(df2[col].dropna()))
            ) * 100 if overlap else 0
            
            if overlap_pct > 50:  # Significant overlap
                relationships.append({
                    "type": "potential_foreign_key",
                    "column": col,
                    "overlap_percentage": round(overlap_pct, 2)
                })
        
        return relationships
    
    @staticmethod
    def infer_entity_types(df: pd.DataFrame) -> Dict[str, str]:
        """
        Infer what type of entity each column represents.
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Dictionary mapping column names to entity types
        """
        entity_types = {}
        
        for col in df.columns:
            col_lower = col.lower()
            
            # Pattern matching for common entity types
            if any(keyword in col_lower for keyword in ['id', 'code', 'key']):
                entity_types[col] = 'identifier'
            elif any(keyword in col_lower for keyword in ['name', 'title', 'label']):
                entity_types[col] = 'name'
            elif any(keyword in col_lower for keyword in ['date', 'time', 'timestamp']):
                entity_types[col] = 'temporal'
            elif any(keyword in col_lower for keyword in ['cost', 'price', 'amount', 'fee']):
                entity_types[col] = 'monetary'
            elif any(keyword in col_lower for keyword in ['quantity', 'count', 'number']):
                entity_types[col] = 'quantity'
            elif any(keyword in col_lower for keyword in ['location', 'address', 'city']):
                entity_types[col] = 'location'
            else:
                # Infer from data type
                if pd.api.types.is_numeric_dtype(df[col]):
                    entity_types[col] = 'numeric'
                elif pd.api.types.is_datetime64_any_dtype(df[col]):
                    entity_types[col] = 'temporal'
                else:
                    entity_types[col] = 'categorical'
        
        return entity_types
    
    @staticmethod
    def build_summary_statistics(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Build comprehensive summary statistics.
        
        Args:
            df: DataFrame to summarize
            
        Returns:
            Summary statistics dictionary
        """
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        summary = {
            "overview": {
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "numeric_columns": len(numeric_cols),
                "categorical_columns": len(df.columns) - len(numeric_cols),
                "memory_usage_mb": round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
            },
            "completeness": {
                "total_missing": int(df.isnull().sum().sum()),
                "completeness_percentage": round(
                    (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100, 2
                )
            }
        }
        
        # Numeric summary
        if len(numeric_cols) > 0:
            summary["numeric_summary"] = df[numeric_cols].describe().to_dict()
        
        return summary
