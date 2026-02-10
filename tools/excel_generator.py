"""Excel generator - Create Excel workbooks with Solver setup."""

import pandas as pd
from pathlib import Path
from typing import Dict, Any, Union
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from utils.logger import get_logger


logger = get_logger(__name__)


class ExcelGenerator:
    """
    Generate Excel workbooks with optimization model and Solver setup.
    """
    
    def __init__(self):
        self.logger = logger
    
    def generate_workbook(
        self,
        model: Dict[str, Any],
        data: Dict[str, Any],
        filepath: Union[str, Path]
    ):
        """
        Create Excel workbook with Solver setup.
        
        Args:
            model: Model specification
            data: Clean data
            filepath: Output file path
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        wb = Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Create sheets
        self._create_instructions_sheet(wb, model)
        self._create_data_sheets(wb, data)
        self._create_decision_variables_sheet(wb, model)
        self._create_objective_sheet(wb, model)
        self._create_constraints_sheet(wb, model)
        
        # Save workbook
        wb.save(filepath)
        self.logger.info(f"Generated Excel workbook: {filepath}")
    
    def _create_instructions_sheet(self, wb: Workbook, model: Dict):
        """Create instructions sheet."""
        ws = wb.create_sheet("Instructions", 0)
        
        # Title
        ws['A1'] = "Optimization Model - Instructions"
        ws['A1'].font = Font(size=16, bold=True)
        
        # Instructions
        instructions = [
            "",
            "This workbook contains a complete optimization model.",
            "",
            "Sheet Structure:",
            "1. Data - Input data for the model",
            "2. Decision Variables - Variables to optimize (green cells)",
            "3. Objective - Objective function to minimize/maximize (yellow cell)",
            "4. Constraints - Constraint formulas (must be satisfied)",
            "",
            "How to Solve:",
            "1. Go to Data > Solver (or Analysis > Solver on Mac)",
            "2. Set Objective: Cell in 'Objective' sheet",
            "3. Select Min or Max based on the objective",
            "4. By Changing Variable Cells: Range in 'Decision Variables' sheet",
            "5. Add Constraints from 'Constraints' sheet",
            "6. Select solving method: Simplex LP or GRG Nonlinear",
            "7. Click Solve",
            "",
            f"Model Type: {model.get('model_class', 'MILP')}",
            f"Objective: {model.get('objective', {}).get('sense', 'minimize')}",
        ]
        
        for i, text in enumerate(instructions, start=2):
            ws[f'A{i}'] = text
        
        ws.column_dimensions['A'].width = 70
    
    def _create_data_sheets(self, wb: Workbook, data: Dict):
        """Create data input sheets."""
        if not data:
            return
        
        # Create a single data sheet
        ws = wb.create_sheet("Data")
        
        # Add header
        ws['A1'] = "Input Data"
        ws['A1'].font = Font(bold=True, size=14)
        
        # Add data summary
        row = 3
        for key, value in data.items():
            if isinstance(value, (list, dict)):
                ws[f'A{row}'] = str(key)
                ws[f'A{row}'].font = Font(bold=True)
                ws[f'B{row}'] = str(value)[:100]  # Truncate long values
                row += 1
    
    def _create_decision_variables_sheet(self, wb: Workbook, model: Dict):
        """Create decision variables sheet."""
        ws = wb.create_sheet("Decision Variables")
        
        # Header
        ws['A1'] = "Decision Variables"
        ws['A1'].font = Font(bold=True, size=14)
        
        ws['A3'] = "Variable Name"
        ws['B3'] = "Value"
        ws['C3'] = "Lower Bound"
        ws['D3'] = "Upper Bound"
        ws['E3'] = "Type"
        
        # Style header
        for col in ['A', 'B', 'C', 'D', 'E']:
            ws[f'{col}3'].font = Font(bold=True)
            ws[f'{col}3'].fill = PatternFill(start_color="CCCCCC", fill_type="solid")
        
        # Add variables
        variables = model.get('variables', {})
        row = 4
        for var_name, var_spec in variables.items():
            ws[f'A{row}'] = var_name
            ws[f'B{row}'] = 0  # Initial value
            ws[f'C{row}'] = var_spec.get('bounds', {}).get('lower', 0)
            ws[f'D{row}'] = var_spec.get('bounds', {}).get('upper', 'infinity')
            ws[f'E{row}'] = var_spec.get('domain', 'continuous')
            
            # Highlight value cell (decision variable)
            ws[f'B{row}'].fill = PatternFill(start_color="90EE90", fill_type="solid")
            row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 15
    
    def _create_objective_sheet(self, wb: Workbook, model: Dict):
        """Create objective function sheet."""
        ws = wb.create_sheet("Objective")
        
        # Header
        ws['A1'] = "Objective Function"
        ws['A1'].font = Font(bold=True, size=14)
        
        objective = model.get('objective', {})
        
        ws['A3'] = "Sense:"
        ws['B3'] = objective.get('sense', 'minimize').upper()
        ws['B3'].font = Font(bold=True)
        
        ws['A5'] = "Expression:"
        ws['B5'] = objective.get('expression', '')
        
        ws['A7'] = "Objective Value:"
        ws['B7'] = "=0"  # Placeholder formula
        ws['B7'].fill = PatternFill(start_color="FFFF00", fill_type="solid")
        ws['B7'].font = Font(bold=True)
        
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 50
    
    def _create_constraints_sheet(self, wb: Workbook, model: Dict):
        """Create constraints sheet."""
        ws = wb.create_sheet("Constraints")
        
        # Header
        ws['A1'] = "Constraints"
        ws['A1'].font = Font(bold=True, size=14)
        
        ws['A3'] = "Name"
        ws['B3'] = "Expression"
        ws['C3'] = "Business Rule"
        ws['D3'] = "Type"
        
        # Style header
        for col in ['A', 'B', 'C', 'D']:
            ws[f'{col}3'].font = Font(bold=True)
            ws[f'{col}3'].fill = PatternFill(start_color="CCCCCC", fill_type="solid")
        
        # Add constraints
        constraints = model.get('constraints', [])
        row = 4
        for constraint in constraints:
            ws[f'A{row}'] = constraint.get('name', f'Constraint_{row-3}')
            ws[f'B{row}'] = constraint.get('expression', '')
            ws[f'C{row}'] = constraint.get('business_rule', '')
            ws[f'D{row}'] = constraint.get('type', 'hard')
            row += 1
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 40
        ws.column_dimensions['D'].width = 10
