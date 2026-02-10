"""Sample shift scheduling data generator."""

import pandas as pd
from pathlib import Path


def generate_sample_data():
    """Generate sample employee shift scheduling data."""
    
    # Employees
    employees = pd.DataFrame({
        'Employee ID': ['EMP001', 'EMP002', 'EMP003', 'EMP004', 'EMP005'],
        'Name': ['Alice Johnson', 'Bob Smith', 'Carol Davis', 'David Lee', 'Eve Martinez'],
        'Hourly Rate': [25, 20, 22, 24, 21],
        'Max Hours Per Week': [40, 35, 40, 38, 40]
    })
    
    # Shifts
    shifts = pd.DataFrame({
        'Shift ID': ['SHIFT_MON_M', 'SHIFT_MON_E', 'SHIFT_TUE_M', 'SHIFT_TUE_E', 
                     'SHIFT_WED_M', 'SHIFT_WED_E', 'SHIFT_THU_M', 'SHIFT_THU_E',
                     'SHIFT_FRI_M', 'SHIFT_FRI_E'],
        'Day': ['Monday', 'Monday', 'Tuesday', 'Tuesday', 'Wednesday', 'Wednesday',
                'Thursday', 'Thursday', 'Friday', 'Friday'],
        'Shift': ['Morning', 'Evening', 'Morning', 'Evening', 'Morning', 'Evening',
                  'Morning', 'Evening', 'Morning', 'Evening'],
        'Start Time': ['08:00', '16:00', '08:00', '16:00', '08:00', '16:00',
                       '08:00', '16:00', '08:00', '16:00'],
        'End Time': ['16:00', '24:00', '16:00', '24:00', '16:00', '24:00',
                     '16:00', '24:00', '16:00', '24:00'],
        'Required Staff': [2, 1, 2, 1, 2, 2, 2, 1, 2, 1]
    })
    
    # Availability (1 = available, 0 = not available)
    availability_data = {
        'Employee ID': [],
        'Shift ID': [],
        'Available': []
    }
    
    import random
    random.seed(42)
    
    for emp_id in employees['Employee ID']:
        for shift_id in shifts['Shift ID']:
            availability_data['Employee ID'].append(emp_id)
            availability_data['Shift ID'].append(shift_id)
            # 80% chance of being available
            availability_data['Available'].append(1 if random.random() > 0.2 else 0)
    
    availability = pd.DataFrame(availability_data)
    
    return {
        'Employees': employees,
        'Shifts': shifts,
        'Availability': availability
    }


def save_sample_data(output_dir: str = "workspace/input"):
    """Save sample data to Excel file."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    data = generate_sample_data()
    
    filepath = Path(output_dir) / "sample_shift_scheduling.xlsx"
    
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        for sheet_name, df in data.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    print(f"✅ Sample data saved to: {filepath}")
    return filepath


if __name__ == "__main__":
    save_sample_data()
