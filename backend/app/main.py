from fastapi import FastAPI
from app.api.v1.schedule import router as schedule_router

app = FastAPI(
    title="AI Shift Schedule Insight & Conflict Analyzer",
    version="0.1.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Register the schedule endpoints
app.include_router(schedule_router)