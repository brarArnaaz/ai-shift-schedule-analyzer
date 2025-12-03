# backend/app/models/analysis.py
from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel

from .domain import Department, Employee, Shift


class ParsedSchedule(BaseModel):
    """
    Normalized representation of a schedule that the analyzer works with.

    Built from domain entities: departments, employees, and shifts.
    """
    departments: List[Department]
    employees: List[Employee]
    shifts: List[Shift]


class ConflictType(str, Enum):
    OVERLAP = "overlap"
    REST_VIOLATION = "rest_violation"
    SHIFT_TOO_LONG = "shift_too_long"
    WEEKLY_HOURS_LIMIT = "weekly_hours_limit"
    CONSECUTIVE_DAYS_LIMIT = "consecutive_days_limit"
    ROLE_MISMATCH = "role_mismatch"


class ConflictSeverity(str, Enum):
    HARD = "hard"
    SOFT = "soft"


class Conflict(BaseModel):
    """
    Represents a rule violation affecting one employee,
    involving one or more shifts.
    """
    type: ConflictType
    severity: ConflictSeverity

    employee_id: str            # who is affected
    shift_ids: List[str]        # which shifts are involved (by id)

    description: str            # human-readable summary for UI/AI

    # Convenience window for visualization (e.g. highlight on a timeline)
    start: datetime
    end: datetime


class Metrics(BaseModel):
    """
    Per-employee staffing metrics used for risk scoring and insights.
    """
    employee_id: str
    total_hours: float
    overtime_hours: float
    night_shifts: int
    weekend_shifts: int
    risk_score: float


class AnalysisResult(BaseModel):
    """
    Full result returned by the analyzer endpoint.
    """
    schedule: ParsedSchedule

    conflicts: List[Conflict] = []
    metrics: List[Metrics] = []

    overall_risk_score: float = 0.0
    ai_summary: Optional[str] = None
    ai_recommendations: Optional[List[str]] = None
