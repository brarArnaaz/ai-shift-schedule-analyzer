# backend/app/models/domain.py
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class Department(BaseModel):
    """
    Logical department/unit in the hospital (ICU, ER, OR, etc.).
    """
    id: str        # e.g. "ICU", "ER", "OR1", or "42"
    name: str      # e.g. "Intensive Care Unit"


class Employee(BaseModel):
    """
    Core employee entity.

    Normalized form: does NOT embed shifts directly.
    """
    id: str                   # employee_id from CSV/source
    name: str
    primary_role: str         # e.g. "RN", "LPN", "Attending"
    department_ids: List[str] # departments they can work in (refs Department.id)


class Shift(BaseModel):
    """
    A single scheduled shift instance.

    Links an employee to a department over a time window.
    """
    id: Optional[str] = None      # optional; useful later if persisted to DB
    employee_id: str              # refs Employee.id
    department_id: str            # refs Department.id

    # Typically same as employee.primary_role but can differ (floating/charge)
    role: Optional[str] = None

    start: datetime
    end: datetime
