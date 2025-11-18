import unittest

from puzzle_logic import LEFT, RIGHT, PuzzleState


class PuzzleLogicTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state = PuzzleState()

    def board(self, *items: str) -> None:
        for item in items:
            success, _ = self.state.toggle_item(item)
            self.assertTrue(success, msg=f"Failed to toggle {item}")

    def disembark(self, *items: str) -> None:
        for item in items:
            if self.state.positions[item] == "boat":
                success, _ = self.state.toggle_item(item)
                self.assertTrue(success)

    def test_initial_state(self) -> None:
        self.assertFalse(self.state.is_state_unsafe())
        self.assertFalse(self.state.is_solved())
        self.assertEqual(self.state.boat_side, LEFT)

    def test_move_requires_farmer(self) -> None:
        self.board("fox")
        success, message = self.state.move_boat()
        self.assertFalse(success)
        self.assertIn("farmer", message.lower())

    def test_detects_unsafe_state(self) -> None:
        self.board("farmer", "cabbage")
        success, message = self.state.move_boat()
        self.assertFalse(success)
        self.assertIn("unsafe", message.lower())
        self.assertTrue(self.state.is_state_unsafe())

    def test_happy_path_solution(self) -> None:
        # 1) Farmer and rabbit cross
        self.board("farmer", "rabbit")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("rabbit")

        # 2) Farmer returns alone
        self.board("farmer")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("farmer")

        # 3) Farmer takes fox over
        self.board("farmer", "fox")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("fox")

        # 4) Farmer brings rabbit back
        self.board("farmer", "rabbit")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("rabbit")

        # 5) Farmer takes cabbage across
        self.board("farmer", "cabbage")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("cabbage")

        # 6) Farmer returns alone
        self.board("farmer")
        success, _ = self.state.move_boat()
        self.assertTrue(success)
        self.disembark("farmer")

        # 7) Farmer escorts rabbit one last time
        self.board("farmer", "rabbit")
        success, message = self.state.move_boat()
        self.assertTrue(success)
        self.assertTrue(self.state.is_solved(), msg=message)


if __name__ == "__main__":
    unittest.main()
