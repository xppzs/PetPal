from agents.drive_engine import DriveEngine
from memory.foresight import extract_foresight_candidate


def test_drive_metabolism_grows_social_tension_over_time():
    engine = DriveEngine(clock=0)

    engine.tick(now=7200)

    assert engine.tension["connection"] == 0.3
    assert engine.tension["novelty"] == 0.1


def test_user_plan_becomes_a_foresight_candidate():
    candidate = extract_foresight_candidate("我周末准备去看望家人")

    assert candidate is not None
    assert candidate["category"] == "user_plan"
    assert candidate["time_range"] == "周末"
