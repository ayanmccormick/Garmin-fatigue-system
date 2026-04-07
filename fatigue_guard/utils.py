import json
from pathlib import Path

from fatigue_guard.models import DailyWearableRecord
from fatigue_guard.scoring import FatigueInput, compute_fatigue, compute_trend
from fatigue_guard.models import RawDataRecord


# Goal of this file is to load records, convert records into
# a scoring input, compute fatigue, compute trend from recent history
# and return structured daily results

def load_mock_data(filepath: str) -> list[DailyWearableRecord]:
    with open(filepath, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    return [DailyWearableRecord(**row) for row in raw_data]

def score_daily_records(records: list[DailyWearableRecord]) -> list[dict]:
    results = []
    fatigue_history = []

    for record in records:
        fatigue_input = FatigueInput(
            sleep_hours=record.sleep_hours,
            sleep_efficiency= record.sleep_efficiency,
            hrv=record.hrv,
            hrv_baseline=record.hrv_baseline,
            resting_hr=record.resting_hr,
            resting_hr_baseline=record.resting_hr_baseline,
            activity_load=record.activity_load,
            activity_load_baseline=record.activity_load_baseline,
        )
        result = compute_fatigue(fatigue_input)
        previous_scores = fatigue_history[-3:]
        trend = compute_trend(result.fatigue_score, previous_scores)
        results.append(
            {
                "date": record.date,
                "fatigue_score": result.fatigue_score,
                "trend": trend,
                "confidence": result.confidence,
                "components": result.components,
            }
        )

        fatigue_history.append(result.fatigue_score)

    return results

### Adding functionality to process less clean data and engineer features

def load_raw_mock_data(filepath: str) -> list[RawDataRecord]:
    with open(filepath, "r", encoding="utf-8") as file:
        raw_data = json.load(file)
    return [DailyWearableRecord(**row) for row in raw_data]

def rolling_average(values: list[float]) -> float:
    if not values:
        return 0.0
    return (sum(values) / len(values))

def compute_activity_load(steps: int, active_minutes: float) -> float:
    return (steps / 100.0) + (active_minutes * 0.8)

def compute_features(raw_record: RawDataRecord,
                     history: list[RawDataRecord],
                     baseline_window: int = 3) -> FatigueInput:
    
    recent_history = history[-baseline_window:]
    sleep_hours = round(raw_record.sleep_minutes / 60.0, 1)
    hrv = raw_record.hrv_nightly_average
    resting_hr = raw_record.resting_hr_avg
    activity_load = compute_activity_load(raw_record.steps, raw_record.activity_minutes)
    historical_resting_hr = [record.resting_hr_avg for record in recent_history]
    historical_hrv = [record.hrv_nightly_average for record in recent_history]
    historical_activity_load = [
        compute_activity_load(record.steps, record.activity_minutes)
        for record in recent_history
    ]
    hrv_baseline = round(rolling_average(historical_hrv), 1)
    resting_hr_baseline = round(rolling_average(historical_resting_hr), 1)
    activity_load_baseline = round(rolling_average(historical_activity_load), 1)
    
    if hrv_baseline == 0: hrv_baseline = hrv
    if resting_hr_baseline == 0: resting_hr_baseline = resting_hr
    if activity_load_baseline == 0: activity_load_baseline = activity_load

    return FatigueInput(
        sleep_hours = sleep_hours,
        sleep_efficiency = raw_record.sleep_efficiency,
        hrv = hrv,
        hrv_baseline = hrv_baseline,
        resting_hr = resting_hr,
        resting_hr_baseline = resting_hr_baseline,
        activity_load=round(activity_load, 1),
        activity_load_baseline=activity_load_baseline,
    )

def process_raw_records(records: list[RawDataRecord]) -> list[dict]:
    results = []
    raw_history = []
    fatigue_history = []

    for record in records:
        fatigue_input = compute_features(record, raw_history)
        result = compute_fatigue(fatigue_input)

        previous_scores = fatigue_history[-3:]
        trend = compute_trend(result.fatigue_score, previous_scores)

        results.append(
            {
                "date": record.date,
                "fatigue_score": result.fatigue_score,
                "trend": trend,
                "confidence": result.confidence,
                "components": result.components,
                "fatigue_input": {
                    "sleep_hours": fatigue_input.sleep_hours,
                    "sleep_efficiency": fatigue_input.sleep_efficiency,
                    "hrv": fatigue_input.hrv,
                    "hrv_baseline": fatigue_input.hrv_baseline,
                    "resting_hr": fatigue_input.resting_hr,
                    "resting_hr_baseline": fatigue_input.resting_hr_baseline,
                    "activity_load": fatigue_input.activity_load,
                    "activity_load_baseline": fatigue_input.activity_load_baseline,
                }
            }
        )

        raw_history.append(record)
        fatigue_history.append(result.fatigue_score)

    return results