"""Unit tests for Open Source Odyssey."""

import unittest

from open_source_odyssey.cli import run_game
from open_source_odyssey.engine import GameState
from open_source_odyssey.story import SCENES


class TestOpenSourceOdyssey(unittest.TestCase):
    def test_all_choice_targets_exist(self) -> None:
        for scene_id, scene in SCENES.items():
            for choice in scene.choices:
                self.assertIn(
                    choice.target,
                    SCENES,
                    f"Scene '{scene_id}' points to unknown target '{choice.target}'",
                )

    def test_all_endings_are_reachable(self) -> None:
        expected_endings = {sid for sid, scene in SCENES.items() if scene.ending_rank is not None}
        self.assertGreaterEqual(len(expected_endings), 5)

        visited = set()
        stack = ["start"]
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            for choice in SCENES[current].choices:
                stack.append(choice.target)

        self.assertTrue(expected_endings.issubset(visited))

    def test_legendary_ending_path(self) -> None:
        state = GameState()
        for idx in (0, 0, 0, 0):
            state.apply_choice(idx)

        self.assertTrue(state.is_finished)
        self.assertEqual(state.current_scene_id, "ending_legendary")
        self.assertIn("Debug Logs", state.inventory)
        self.assertIn("Test Suite", state.inventory)
        self.assertIn("Maintainer Approval", state.inventory)
        self.assertGreater(state.score(), 250)

    def test_rollback_ending_path(self) -> None:
        state = GameState()
        state.apply_choice(2)  # rush_pr
        state.apply_choice(1)  # ending_rollback
        self.assertTrue(state.is_finished)
        self.assertEqual(state.current_scene_id, "ending_rollback")

    def test_demo_playthrough_completes(self) -> None:
        lines: list[str] = []
        final_state = run_game(no_color=True, demo=True, output_fn=lines.append)
        self.assertTrue(final_state.is_finished)
        self.assertEqual(final_state.current_scene_id, "ending_legendary")
        rendered = "\n".join(lines)
        self.assertIn("OPEN SOURCE LEGEND", rendered)


if __name__ == "__main__":
    unittest.main()
