import io
from typing import Dict, List

import pandas as pd

from app.models.domain import Department, Employee, Shift
from app.models.analysis import ParsedSchedule


# Required columns in the input CSV file
REQUIRED_COLUMNS = [
    "employee_id",
    "employee_name",
    "primary_role",
    "department_id",
    "department_name",
    "start",
    "end",
]


def parse_schedule_csv(file_bytes: bytes) -> ParsedSchedule:
    """
    Parse the uploaded CSV bytes into a normalized ParsedSchedule.

    - Reads CSV into a DataFrame
    - Validates required columns
    - Builds:
        - unique Departments
        - unique Employees (with department_ids)
        - Shifts for each row
    """

    # 1) Read CSV into a DataFrame
    df = pd.read_csv(io.BytesIO(file_bytes))

    # 2) Validate required columns
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")

    # 3) Build Departments (deduplicated by id)
    departments_by_id: Dict[str, Department] = {}

    # 4) Build Employees (deduplicated by id, accumulate department_ids as a set)
    employees_by_id: Dict[str, Employee] = {}
    employee_department_map: Dict[str, set] = {}

    # 5) Build Shifts list
    shifts: List[Shift] = []

    for idx, row in df.iterrows():
        emp_id = str(row["employee_id"])
        emp_name = str(row["employee_name"])
        primary_role = str(row["primary_role"])

        dept_id = str(row["department_id"])
        dept_name = str(row["department_name"])

        # --- Departments ---
        if dept_id not in departments_by_id:
            departments_by_id[dept_id] = Department(
                id=dept_id,
                name=dept_name,
            )

        # --- Employees ---
        if emp_id not in employees_by_id:
            employees_by_id[emp_id] = Employee(
                id=emp_id,
                name=emp_name,
                primary_role=primary_role,
                department_ids=[],
            )

        if emp_id not in employee_department_map:
            employee_department_map[emp_id] = set()
        employee_department_map[emp_id].add(dept_id)

        # --- Shifts ---
        # Optional: create a string id for the shift, e.g. row index
        shift_id = f"shift_{idx}"

        shift = Shift(
            id=shift_id,
            employee_id=emp_id,
            department_id=dept_id,
            role=primary_role,  # can refine later if needed
            start=row["start"],
            end=row["end"],
        )
        shifts.append(shift)

    # 6) Update employees with their department_ids from the set we built
    for emp_id, emp in employees_by_id.items():
        dept_ids_for_emp = sorted(employee_department_map.get(emp_id, []))
        employees_by_id[emp_id] = Employee(
            id=emp.id,
            name=emp.name,
            primary_role=emp.primary_role,
            department_ids=dept_ids_for_emp,
        )

    # 7) Build ParsedSchedule
    parsed_schedule = ParsedSchedule(
        departments=list(departments_by_id.values()),
        employees=list(employees_by_id.values()),
        shifts=shifts,
    )

    return parsed_schedule
