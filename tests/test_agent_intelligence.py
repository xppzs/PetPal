import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from agents.drive_engine import DriveEngine
from memory.foresight import extract_foresight_candidate


class DriveEngineTests(unittest.TestCase):
    def test_connection_and_novelty_tension_grow_while_the_user_is_away(self):
        engine = DriveEngine(clock=0)

        engine.tick(now=7200)

        self.assertAlmostEqual(engine.tension["connection"], 0.3)
        self.assertAlmostEqual(engine.tension["novelty"], 0.1)

    def test_user_interaction_relaxes_social_drives(self):
        engine = DriveEngine(clock=0)
        engine.tension.update(connection=1.0, novelty=0.8, expression=0.6)

        engine.apply_user_interaction()

        self.assertLess(engine.tension["connection"], 1.0)
        self.assertLess(engine.tension["novelty"], 0.8)
        self.assertLess(engine.tension["expression"], 0.6)

    def test_strongest_impulse_only_returns_a_drive_above_threshold(self):
        engine = DriveEngine(clock=0)
        self.assertIsNone(engine.strongest_impulse(threshold=0.8))

        engine.tension["play"] = 0.9

        impulse = engine.strongest_impulse(threshold=0.8)
        self.assertIsNotNone(impulse)
        self.assertEqual(impulse.drive_id, "play")


class ForesightExtractionTests(unittest.TestCase):
    def test_extracts_a_local_foresight_from_a_future_plan(self):
        candidate = extract_foresight_candidate("我明天上午要去医院复查")

        self.assertIsNotNone(candidate)
        self.assertEqual(candidate["category"], "user_plan")
        self.assertIn("明天", candidate["prediction"])

    def test_ignores_messages_without_a_future_plan(self):
        self.assertIsNone(extract_foresight_candidate("今天天气不错"))


if __name__ == "__main__":
    unittest.main()
