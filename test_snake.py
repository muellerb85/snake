"""Automated acceptance and unit tests for the Snake game."""

from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from snake_logic import (
    DOWN,
    GRID_SIZE,
    INITIAL_TICK_MS,
    LEFT,
    MAX_INPUT_QUEUE,
    MIN_TICK_MS,
    Point,
    RIGHT,
    SnakeGame,
    UP,
)


class SnakeAcceptanceTests(unittest.TestCase):
    """Covers all mandatory test cases from GEMINI.md and core edge cases."""

    def test_fast_u_turn_within_one_tick_no_self_collision(self) -> None:
        """Pressing UP then LEFT in one tick while moving RIGHT executes a clean U-turn."""
        game = SnakeGame()
        game.start()
        game.snake = [Point(5, 5), Point(4, 5), Point(3, 5), Point(2, 5)]
        game.direction = RIGHT
        game.food = Point(15, 15)

        self.assertTrue(game.queue_direction(UP))
        self.assertTrue(game.queue_direction(LEFT))

        self.assertEqual(game.step(), "moved")
        self.assertEqual(game.direction, UP)
        self.assertEqual(game.snake[0], Point(5, 4))

        self.assertEqual(game.step(), "moved")
        self.assertEqual(game.direction, LEFT)
        self.assertEqual(game.snake[0], Point(4, 4))
        self.assertEqual(game.game_state, "playing")

    def test_direct_180_reversal_and_duplicates_ignored_and_queue_capped(self) -> None:
        """Direct 180-degree turns and duplicates are rejected; queue cap is enforced."""
        game = SnakeGame()
        game.start()
        game.direction = RIGHT

        # Opposite of RIGHT is ignored.
        self.assertFalse(game.queue_direction(LEFT))
        # Duplicate of current direction is ignored.
        self.assertFalse(game.queue_direction(RIGHT))

        # Queue up to MAX_INPUT_QUEUE valid turns.
        self.assertTrue(game.queue_direction(UP))
        # Opposite of queued UP is ignored.
        self.assertFalse(game.queue_direction(DOWN))
        # Duplicate of queued UP is ignored.
        self.assertFalse(game.queue_direction(UP))

        self.assertTrue(game.queue_direction(LEFT))
        self.assertTrue(game.queue_direction(DOWN))
        self.assertEqual(len(game.input_queue), MAX_INPUT_QUEUE)
        # 4th turn exceeds queue limit.
        self.assertFalse(game.queue_direction(RIGHT))

    def test_wall_mode_classic_kills_and_wrap_teleports(self) -> None:
        """Classic mode ends the game at walls; wrap mode wraps via modulo."""
        classic = SnakeGame(wall_mode="classic")
        classic.start()
        classic.snake = [Point(GRID_SIZE - 1, 5), Point(GRID_SIZE - 2, 5), Point(GRID_SIZE - 3, 5)]
        classic.direction = RIGHT
        classic.food = Point(0, 0)

        self.assertEqual(classic.step(), "gameover")
        self.assertEqual(classic.game_state, "gameover")

        wrap = SnakeGame(wall_mode="classic")
        self.assertEqual(wrap.toggle_wall_mode(), "wrap")
        wrap.start()
        wrap.food = Point(10, 10)

        # Right -> Left wrap
        wrap.snake = [Point(GRID_SIZE - 1, 5), Point(GRID_SIZE - 2, 5), Point(GRID_SIZE - 3, 5)]
        wrap.direction = RIGHT
        self.assertEqual(wrap.step(), "moved")
        self.assertEqual(wrap.snake[0], Point(0, 5))

        # Left -> Right wrap
        wrap.snake = [Point(0, 5), Point(1, 5), Point(2, 5)]
        wrap.direction = LEFT
        self.assertEqual(wrap.step(), "moved")
        self.assertEqual(wrap.snake[0], Point(GRID_SIZE - 1, 5))

        # Top -> Bottom wrap
        wrap.snake = [Point(5, 0), Point(5, 1), Point(5, 2)]
        wrap.direction = UP
        self.assertEqual(wrap.step(), "moved")
        self.assertEqual(wrap.snake[0], Point(5, GRID_SIZE - 1))

        # Bottom -> Top wrap
        wrap.snake = [Point(5, GRID_SIZE - 1), Point(5, GRID_SIZE - 2), Point(5, GRID_SIZE - 3)]
        wrap.direction = DOWN
        self.assertEqual(wrap.step(), "moved")
        self.assertEqual(wrap.snake[0], Point(5, 0))

    def test_food_never_spawns_on_snake_body(self) -> None:
        """Even on an almost full board, spawned food always lands on a free cell."""
        game = SnakeGame(grid_size=4)
        game.start()
        # Occupy 14 of 16 cells, leaving (3, 3) and (3, 2) free; head moves to (3, 2).
        game.snake = [
            Point(2, 2), Point(1, 2), Point(0, 2),
            Point(0, 3), Point(1, 3), Point(2, 3),
            Point(0, 1), Point(1, 1), Point(2, 1), Point(3, 1),
            Point(3, 0), Point(2, 0), Point(1, 0), Point(0, 0),
        ]
        game.direction = RIGHT
        game.food = Point(3, 2)

        self.assertEqual(game.step(), "ate")
        self.assertEqual(game.food, Point(3, 3))
        self.assertNotIn(game.food, game.snake)

    def test_high_score_persists_across_restarts(self) -> None:
        """High score is saved to disk and reloaded by a fresh SnakeGame instance."""
        with tempfile.TemporaryDirectory() as tmpdir:
            score_file = Path(tmpdir) / "highscore.json"

            game1 = SnakeGame(high_score_path=score_file)
            game1.start()
            game1.snake = [Point(4, 5), Point(3, 5), Point(2, 5)]
            game1.direction = RIGHT
            game1.food = Point(5, 5)
            self.assertEqual(game1.step(), "ate")
            game1.food = Point(6, 5)
            self.assertEqual(game1.step(), "ate")
            self.assertEqual(game1.score, 2)
            self.assertEqual(game1.high_score, 2)

            # Simulate restarting the app later.
            game2 = SnakeGame(high_score_path=score_file)
            self.assertEqual(game2.high_score, 2)
            game2.start()
            game2.snake = [Point(4, 5), Point(3, 5), Point(2, 5)]
            game2.direction = RIGHT
            game2.food = Point(5, 5)
            self.assertEqual(game2.step(), "ate")
            # Lower score does not overwrite higher record.
            self.assertEqual(game2.score, 1)
            self.assertEqual(game2.high_score, 2)

    def test_chasing_tail_in_loop_does_not_cause_false_gameover(self) -> None:
        """Moving into the vacating tail tip when not eating is valid; eating there collides."""
        game = SnakeGame()
        game.start()
        # 2x2 closed loop: head at (5, 5), tail tip at (5, 6), moving DOWN.
        game.snake = [Point(5, 5), Point(6, 5), Point(6, 6), Point(5, 6)]
        game.direction = DOWN
        game.food = Point(10, 10)  # Not eating on this step

        self.assertEqual(game.step(), "moved")
        self.assertEqual(game.game_state, "playing")
        self.assertEqual(game.snake, [Point(5, 6), Point(5, 5), Point(6, 5), Point(6, 6)])

        # Hitting a non-tail body segment triggers gameover.
        game.snake = [
            Point(5, 5), Point(6, 5), Point(6, 6), Point(5, 6), Point(4, 6), Point(4, 5)
        ]
        game.direction = RIGHT  # (6, 5) is neck/body, not tail tip
        self.assertEqual(game.step(), "gameover")
        self.assertEqual(game.game_state, "gameover")

    def test_speed_progression_pause_and_restart(self) -> None:
        """Speed increases with score down to MIN_TICK_MS; pause & restart work cleanly."""
        game = SnakeGame()
        self.assertEqual(game.tick_ms, INITIAL_TICK_MS)

        game.start()
        self.assertEqual(game.game_state, "playing")

        game.toggle_pause()
        self.assertEqual(game.game_state, "paused")
        self.assertEqual(game.step(), "idle")

        game.toggle_pause()
        self.assertEqual(game.game_state, "playing")

        game.score = 100
        self.assertEqual(game.tick_ms, MIN_TICK_MS)

        game.game_state = "gameover"
        game.start()
        self.assertEqual(game.game_state, "playing")
        self.assertEqual(game.score, 0)
        self.assertEqual(game.tick_ms, INITIAL_TICK_MS)

    def test_tkinter_ui_smoke(self) -> None:
        """Verify SnakeApp builds, toggles modes/mute, steps, and tears down cleanly."""
        import tkinter as tk
        from main import SnakeApp

        with tempfile.TemporaryDirectory() as tmpdir:
            root = tk.Tk()
            root.withdraw()
            try:
                app = SnakeApp(root, high_score_path=Path(tmpdir) / "highscore.json")
                app.sound.muted = True
                app._on_toggle_mode()
                self.assertEqual(app.game.wall_mode, "wrap")
                app._on_toggle_mute()
                self.assertFalse(app.sound.muted)
                app.sound.muted = True

                app.game.start()
                app._on_tick()
                self.assertEqual(app.game.game_state, "playing")
                app._toggle_pause()
                self.assertEqual(app.game.game_state, "paused")
                app._cancel_tick()
            finally:
                root.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
