from fatigue_guard.scoring import FatigueInput, compute_fatigue


def test_good_day_has_lower_fatigue_than_bad_day():
    good_day = FatigueInput(
        sleep_hours=8.1,
        sleep_efficiency=0.92,
        hrv=56,
        hrv_baseline=52,
        resting_hr=54,
        resting_hr_baseline=56,
        activity_load=58,
        activity_load_baseline=60,
    )

    bad_day = FatigueInput(
        sleep_hours=4.9,
        sleep_efficiency=0.71,
        hrv=38,
        hrv_baseline=52,
        resting_hr=62,
        resting_hr_baseline=56,
        activity_load=95,
        activity_load_baseline=60,
    )

    good_result = compute_fatigue(good_day)
    bad_result = compute_fatigue(bad_day)

    assert good_result.fatigue_score < bad_result.fatigue_score


def test_missing_baseline_lowers_confidence():
    missing_day = FatigueInput(
        sleep_hours=6.7,
        sleep_efficiency=0.83,
        hrv=45,
        hrv_baseline=0,
        resting_hr=58,
        resting_hr_baseline=56,
        activity_load=72,
        activity_load_baseline=0,
    )

    result = compute_fatigue(missing_day)

    assert result.confidence == "low"


def test_fatigue_score_stays_in_valid_range():
    sample = FatigueInput(
        sleep_hours=6.5,
        sleep_efficiency=0.80,
        hrv=42,
        hrv_baseline=50,
        resting_hr=60,
        resting_hr_baseline=56,
        activity_load=75,
        activity_load_baseline=60,
    )

    result = compute_fatigue(sample)

    assert 0 <= result.fatigue_score <= 100


def test_component_scores_stay_in_valid_range():
    sample = FatigueInput(
        sleep_hours=4.0,
        sleep_efficiency=0.60,
        hrv=30,
        hrv_baseline=50,
        resting_hr=65,
        resting_hr_baseline=55,
        activity_load=110,
        activity_load_baseline=60,
    )

    result = compute_fatigue(sample)

    for component_score in result.components.values():
        assert 0 <= component_score <= 100