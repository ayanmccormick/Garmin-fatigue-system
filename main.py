from fatigue_guard.scoring import FatigueInput, compute_fatigue
from fastapi import FastAPI
from pydantic import BaseModel
from fatigue_guard.utils import load_mock_data, score_daily_records, load_raw_mock_data, process_raw_records
from fatigue_guard.models import DailyWearableRecord, RawDataRecord

app = FastAPI()

class ScoreRequest(BaseModel):
    sleep_hours: float
    sleep_efficiency: float
    hrv: float
    hrv_baseline: float
    resting_hr: float
    resting_hr_baseline: float
    activity_load: float
    activity_load_baseline: float

@app.get("/health")
def health():
    return{"status": "ok"}

@app.post("/score")
def score(request: ScoreRequest):
    fatigue_input = FatigueInput(
        request.sleep_hours,
        request.sleep_efficiency,
        request.hrv,
        request.hrv_baseline,
        request.resting_hr,
        request.resting_hr_baseline,
        request.activity_load,
        request.activity_load_baseline
    )
    result = compute_fatigue(fatigue_input)

    if result.fatigue_score < 5:
        result.fatigue_score = 5
    return {
        "fatigue_score": result.fatigue_score,
        "trend": result.trend,
        "confidence": result.confidence,
        "components": result.components,
    }

@app.post("/score/history")
def score_history(records: list[DailyWearableRecord]) -> list[dict]:
    results = score_daily_records(records)
    return results

@app.post("/score/history/raw")
def score_history_raw(records: list[RawDataRecord]) -> list[dict]:
    results = process_raw_records(records)
    return results