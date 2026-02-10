"""File handler - Unified interface for reading/writing various file formats."""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Union, Any
import PyPDF2
from openpyxl import load_workbook, Workbook
import json
from utils.logger import get_logger
from utils.exceptions import FileParsingError


logger = get_logger(__name__)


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
            FileParsingError: If file is not valid Excel
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            excel_file = pd.ExcelFile(filepath)
            sheets = {}
            for sheet_name in excel_file.sheet_names:
                sheets[sheet_name] = pd.read_excel(excel_file, sheet_name=sheet_name)
            logger.info(f"Read {len(sheets)} sheets from {filepath.name}")
            return sheets
        except Exception as e:
            raise FileParsingError(f"Error reading Excel file: {e}")
    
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
                df = pd.read_csv(filepath, encoding=encoding, **kwargs)
                logger.info(f"Read CSV with {len(df)} rows from {filepath.name}")
                return df
            except UnicodeDecodeError:
                continue
        
        raise FileParsingError(f"Could not decode CSV file with any standard encoding")
    
    @staticmethod
    def read_pdf(filepath: Union[str, Path]) -> str:
        """
        Extract text from PDF file.
        
        Args:
            filepath: Path to PDF file
            
        Returns:
            Extracted text
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            logger.info(f"Extracted {len(text)} characters from {filepath.name}")
            return text
        except Exception as e:
            raise FileParsingError(f"Error reading PDF file: {e}")
    
    @staticmethod
    def read_json(filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Read JSON file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Parsed JSON data
        """
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        try:
            with open(filepath, 'r') as file:
                data = json.load(file)
            logger.info(f"Read JSON from {filepath.name}")
            return data
        except Exception as e:
            raise FileParsingError(f"Error reading JSON file: {e}")
    
    @staticmethod
    def write_excel(
        data: Dict[str, pd.DataFrame],
        filepath: Union[str, Path],
        **kwargs
    ):
        """
        Write multiple DataFrames to Excel sheets.
        
        Args:
            data: Dictionary mapping sheet names to DataFrames
            filepath: Output file path
            **kwargs: Additional arguments for pd.ExcelWriter
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl', **kwargs) as writer:
                for sheet_name, df in data.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            logger.info(f"Wrote {len(data)} sheets to {filepath.name}")
        except Exception as e:
            raise FileParsingError(f"Error writing Excel file: {e}")
    
    @staticmethod
    def write_csv(
        df: pd.DataFrame,
        filepath: Union[str, Path],
        **kwargs
    ):
        """
        Write DataFrame to CSV file.
        
        Args:
            df: DataFrame to write
            filepath: Output file path
            **kwargs: Additional arguments for df.to_csv
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            df.to_csv(filepath, index=False, **kwargs)
            logger.info(f"Wrote CSV with {len(df)} rows to {filepath.name}")
        except Exception as e:
            raise FileParsingError(f"Error writing CSV file: {e}")
    
    @staticmethod
    def write_json(
        data: Dict[str, Any],
        filepath: Union[str, Path],
        indent: int = 2
    ):
        """
        Write dictionary to JSON file.
        
        Args:
            data: Data to write
            filepath: Output file path
            indent: Indentation level
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(filepath, 'w') as file:
                json.dump(data, file, indent=indent)
            logger.info(f"Wrote JSON to {filepath.name}")
        except Exception as e:
            raise FileParsingError(f"Error writing JSON file: {e}")
    
    @staticmethod
    def get_file_info(filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Get basic information about a file.
        
        Args:
            filepath: Path to file
            
        Returns:
            Dictionary with file information
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        return {
            "name": filepath.name,
            "extension": filepath.suffix,
            "size_bytes": filepath.stat().st_size,
            "size_mb": round(filepath.stat().st_size / (1024 * 1024), 2),
            "absolute_path": str(filepath.absolute())
        }
