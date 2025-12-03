from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.analysis import ParsedSchedule, AnalysisResult
from app.services.schedule.parser import parse_schedule_csv

router = APIRouter(
    prefix="/schedule",
    tags=["schedule"],
)


@router.post("/preview", response_model=ParsedSchedule)
async def preview_schedule(file: UploadFile = File(...)):
    """
    Upload a CSV and return the normalized ParsedSchedule.

    This is primarily for:
    - validating the CSV shape
    - letting the UI preview parsed data
    - debugging parsing issues
    """
    try:
        content = await file.read()
        parsed = parse_schedule_csv(content)
        return parsed
    except ValueError as e:
        # e.g. missing required columns
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse CSV: {e}")


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_schedule(file: UploadFile = File(...)):
    """
    Upload a CSV, parse it into a ParsedSchedule,
    and return a placeholder AnalysisResult.

    In later steps, we'll:
      - run conflict detection
      - compute metrics & risk score
      - plug in AI-generated summary & recommendations
    """
    try:
        content = await file.read()
        parsed = parse_schedule_csv(content)  # ParsedSchedule

        # Placeholder: no real conflicts/metrics yet
        result = AnalysisResult(
            schedule=parsed,
            conflicts=[],
            metrics=[],
            overall_risk_score=0.0,
            ai_summary=(
                "Analysis pipeline stub: no conflict or metrics logic implemented yet. "
                "This endpoint currently just echoes the parsed schedule."
            ),
            ai_recommendations=[
                "Add conflict detection to identify overlapping shifts and rest violations.",
                "Compute per-employee metrics (total hours, overtime, nights, weekends).",
                "Integrate AI to summarize key risks and suggest staffing adjustments.",
                ],
        )
        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze schedule: {e}")
