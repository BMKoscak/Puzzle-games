import unittest

from bridge_puzzle_game import BridgeState
from jug_puzzle_game import JugState


class BridgeStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state = BridgeState()

    def test_solution_sequence_hits_limit(self) -> None:
        # Scout + Runner cross (2 minutes)
        self.state.toggle_person("scout")
        self.state.toggle_person("runner")
        success, _ = self.state.make_move()
        self.assertTrue(success)
        self.assertEqual(self.state.time_elapsed, 2)

        # Scout returns (1 minute)
        self.state.toggle_person("scout")
        success, _ = self.state.make_move()
        self.assertTrue(success)
        self.assertEqual(self.state.time_elapsed, 3)

        # Thinker + Guide cross (10 minutes)
        self.state.toggle_person("thinker")
        self.state.toggle_person("guide")
        success, _ = self.state.make_move()
        self.assertTrue(success)
        self.assertEqual(self.state.time_elapsed, 13)

        # Runner returns (2 minutes)
        self.state.toggle_person("runner")
        success, _ = self.state.make_move()
        self.assertTrue(success)
        self.assertEqual(self.state.time_elapsed, 15)

        # Scout + Runner cross (2 minutes)
        self.state.toggle_person("scout")
        self.state.toggle_person("runner")
        success, message = self.state.make_move()
        self.assertTrue(success)
        self.assertIn("17", message)
        self.assertTrue(all(side == "right" for side in self.state.positions.values()))

    def test_prevent_over_capacity(self) -> None:
        self.state.toggle_person("scout")
        self.state.toggle_person("runner")
        ok, _ = self.state.toggle_person("thinker")
        self.assertFalse(ok)


class JugStateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state = JugState()

    def test_known_solution(self) -> None:
        actions = [
            "fill_small",
            "pour_small_big",
            "fill_small",
            "pour_small_big",
            "empty_big",
            "pour_small_big",
            "fill_small",
            "pour_small_big",
        ]
        for action in actions:
            success, _ = self.state.act(action)
            self.assertTrue(success, msg=f"Action failed: {action}")
        self.assertTrue(self.state.is_solved())
        self.assertEqual(self.state.big, 4)


if __name__ == "__main__":
    unittest.main()
