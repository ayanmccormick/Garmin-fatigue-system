# dataclass helps us define simple data containers
from dataclasses import dataclass
from typing import Dict

# Class that contains the key input metrics for evaluating fatigue
@dataclass
class FatigueInput:
    sleep_hours: float
    sleep_efficiency: float
    hrv: float
    hrv_baseline: float
    resting_hr: float
    resting_hr_baseline: float
    activity_load: float
    activity_load_baseline: float

@dataclass
class FatigueResult:
    fatigue_score: int
    trend: str
    confidence: str
    components: Dict[str, int] # sub scores for explainability
    
# Function that forces the score into the range of 0-100
def clamp(value: float, min_value: int=0, max_value: int=100) -> int:
    return int(max(min_value, min(max_value, value)))
    
def compute_sleep_score(sleep_hours: float, sleep_efficiency: float) -> int:
    sleep_deficit = max(0.0, 8.0 - sleep_hours)
    score = 100 - (sleep_deficit * 15) + (sleep_efficiency * 10)
    return clamp(score)

def compute_hrv_score(hrv: float, hrv_baseline: float) -> int:
    # if hrv baseline is invalid return a neutral value
    if hrv_baseline <= 0:
        return 50
    
    ratio = hrv / hrv_baseline
    score = ratio * 100
    return clamp(score)

def compute_resting_hr_score(resting_hr: float, resting_hr_baseline: float) -> int:
    # handle invalid data
    if (resting_hr_baseline < 20) or (resting_hr_baseline > 300):
        return 50
    
    delta = resting_hr - resting_hr_baseline
    score = 100 - (delta*7)
    return clamp(score)

def compute_activity_load_score(activity_load: float, activity_load_baseline: float) -> int:
    if activity_load_baseline <= 0:
        return 50

    ratio = activity_load / activity_load_baseline
    score = 100 - ((ratio - 1.0) * 40)
    return clamp(score)

def compute_confidence(data: FatigueInput) -> str:
    missing_count = 0

    if data.hrv_baseline <= 0:
        missing_count += 1
    if data.activity_load_baseline <= 0:
        missing_count += 1
    if data.sleep_hours <= 0:
        missing_count += 1
    if missing_count == 0:
        return "high"
    if missing_count == 1:
        return "medium"
    return "low"

def compute_trend(fatigue_score: int, prev_fatigue_scores: list[int]):
    if not prev_fatigue_scores:
        return "stable"
    
    avg = sum(prev_fatigue_scores) / len(prev_fatigue_scores)

    if fatigue_score >= avg + 5:
        return "up"
    if fatigue_score <= avg - 5:
        return "down"
    return "stable"


def compute_fatigue(data: FatigueInput) -> FatigueResult:
    sleep_score = compute_sleep_score(data.sleep_hours, data.sleep_efficiency)
    hrv_score = compute_hrv_score(data.hrv, data.hrv_baseline)
    resting_hr_score = compute_resting_hr_score(data.resting_hr, data.resting_hr_baseline)
    activity_load_score = compute_activity_load_score(data.activity_load, data.activity_load_baseline)
    confidence = compute_confidence(data)

    fatigue_score = (
        0.35 * sleep_score
        + 0.25 * hrv_score
        + 0.20 * resting_hr_score
        + 0.20 * activity_load_score
    )

    fatigue_score = 100 - fatigue_score

    if fatigue_score < 5: fatigue_score = 5

    confidence = compute_confidence(data)
    trend = "stable"

    return FatigueResult(
        fatigue_score = clamp(fatigue_score),
        trend = trend,
        confidence = confidence,
        components = {
            "sleep": sleep_score,
            "hrv": hrv_score,
            "resting_hr": resting_hr_score,
            "activity_load": activity_load_score
        },
    )

def main():
    samples = []
    good_recovery_sample = FatigueInput(8.1, 0.92, 56, 52, 54, 56, 58, 60)
    bad_recovery_sample = FatigueInput(4.9, 0.71, 38, 52, 62, 56, 95, 60)
    missing_recovery_sample = FatigueInput(6.7, 0.83, 45, 0, 58, 56, 72, 0)
    samples.append(good_recovery_sample)
    samples.append(bad_recovery_sample)
    samples.append(missing_recovery_sample)
    for i, s in enumerate(samples):
        print()
        if i==0:
            print("Computing fatigue for good sample")
        if i==1:
            print("Computing fatigue for bad sample")
        if i==2:
            print("Computing fatigue for missing sample")
        sample_score = compute_fatigue(s)
        print(f"Fatigue score: {sample_score.fatigue_score}")
        print(f"Trend: {sample_score.trend}")
        print(f"Confidence: {sample_score.confidence}")
        comps = sample_score.components
        for i, key in enumerate(comps):
            if i==0:
                print(f"Sleep Score: {comps[key]}")
            elif i==1:
                print(f"HRV Score: {comps[key]}")
            elif i==2:
                print(f"Resting HR Score: {comps[key]}")
            elif i==3:
                print(f"Activity Load Score: {comps[key]}")
            else:
                print("Unexpected Behavior")
        

if __name__ == "__main__":
    main()