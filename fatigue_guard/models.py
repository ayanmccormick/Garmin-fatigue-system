from dataclasses import dataclass

@dataclass
class DailyWearableRecord:
    date: str
    sleep_hours: float
    sleep_efficiency: float
    hrv: float
    hrv_baseline: float
    resting_hr: float
    resting_hr_baseline: float
    activity_load: float
    activity_load_baseline: float

@dataclass
class RawDataRecord:
    date: str
    sleep_minutes: float
    sleep_efficiency: float
    hrv_nightly_average: float
    resting_hr_avg: float
    steps: int
    activity_minutes: float
    