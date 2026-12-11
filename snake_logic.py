"""Core game logic and persistence for the classic Snake game."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
import random
from typing import Callable, Iterable


GRID_SIZE = 20
CELL_SIZE = 24
CANVAS_SIZE = GRID_SIZE * CELL_SIZE  # 480x480 px

INITIAL_TICK_MS = 130
MIN_TICK_MS = 65
TICK_SPEED_STEP_MS = 2
MAX_INPUT_QUEUE = 3

COLORS = {
    "bg": "#0D0D12",
    "grid_alt": "#13131B",
    "snake_body": "#00B8D4",
    "snake_head": "#40F0FF",
    "snake_eye": "#0D0D12",
    "food": "#FF6D00",
    "hud_bg": "#151520",
    "text": "#F5F7FA",
    "muted_text": "#9BA3B4",
    "accent": "#40F0FF",
    "danger": "#FF5252",
    "overlay_bg": "#12121A",
}

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

Direction = tuple[int, int]


@dataclass(frozen=True)
class Point:
    """Immutable 2D grid coordinate."""

    x: int
    y: int


def load_high_score(path: Path) -> int:
    """Load the persisted high score from JSON, returning 0 on missing/corrupt data."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        value = int(data.get("high_score", 0))
        return max(0, value)
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0


def save_high_score(path: Path, high_score: int) -> None:
    """Persist the high score to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps({"high_score": max(0, int(high_score))}, indent=2),
        encoding="utf-8",
    )


class SnakeGame:
    """Framework-independent state machine and grid logic for Snake."""

    def __init__(
        self,
        grid_size: int = GRID_SIZE,
        wall_mode: str = "classic",
        high_score_path: Path | None = None,
        rng: random.Random | None = None,
        food_chooser: Callable[[list[Point]], Point] | None = None,
    ) -> None:
        if wall_mode not in ("classic", "wrap"):
            raise ValueError(f"Unsupported wall_mode: {wall_mode}")

        self.grid_size = grid_size
        self.wall_mode = wall_mode
        self.high_score_path = high_score_path
        self._rng = rng or random.Random()
        self._food_chooser = food_chooser

        self.high_score = load_high_score(high_score_path) if high_score_path else 0
        self.snake: list[Point] = []
        self.direction: Direction = RIGHT
        self.input_queue: deque[Direction] = deque()
        self.food: Point | None = None
        self.score = 0
        self.won = False
        self.game_state = "start"

        self.reset(to_playing=False)

    @property
    def tick_ms(self) -> int:
        """Current tick interval in milliseconds, speeding up with score."""
        return max(MIN_TICK_MS, INITIAL_TICK_MS - self.score * TICK_SPEED_STEP_MS)

    def reset(self, to_playing: bool = False) -> None:
        """Reset snake, score, input buffer, and food for a new run."""
        mid_y = self.grid_size // 2
        start_x = max(2, self.grid_size // 2 - 2)
        self.snake = [
            Point(start_x, mid_y),
            Point(start_x - 1, mid_y),
            Point(start_x - 2, mid_y),
        ]
        self.direction = RIGHT
        self.input_queue.clear()
        self.score = 0
        self.won = False
        self.game_state = "playing" if to_playing else "start"
        self.food = self._spawn_food()

    def start(self) -> None:
        """Start or restart the game."""
        if self.game_state == "start":
            self.game_state = "playing"
        elif self.game_state == "gameover":
            self.reset(to_playing=True)

    def toggle_pause(self) -> None:
        """Toggle between 'playing' and 'paused' states."""
        if self.game_state == "playing":
            self.game_state = "paused"
        elif self.game_state == "paused":
            self.game_state = "playing"

    def toggle_wall_mode(self) -> str:
        """Switch between 'classic' (lethal walls) and 'wrap' (torus edges)."""
        self.wall_mode = "wrap" if self.wall_mode == "classic" else "classic"
        return self.wall_mode

    def queue_direction(self, new_dir: Direction) -> bool:
        """Buffer a turn if valid against the last planned direction.

        Prevents 180-degree instant reversals and duplicate consecutive entries.
        If the game is in 'start', a valid turn starts gameplay immediately.
        """
        if self.game_state == "start":
            # Avoid starting by reversing straight into the initial body.
            if self._is_opposite(new_dir, self.direction):
                return False
            self.game_state = "playing"
            if new_dir != self.direction:
                self.input_queue.append(new_dir)
            return True

        if self.game_state != "playing":
            return False

        if len(self.input_queue) >= MAX_INPUT_QUEUE:
            return False

        last_planned = self.input_queue[-1] if self.input_queue else self.direction
        if new_dir == last_planned or self._is_opposite(new_dir, last_planned):
            return False

        self.input_queue.append(new_dir)
        return True

    def step(self) -> str:
        """Advance the simulation by one fixed tick.

        Returns one of: 'idle', 'moved', 'ate', 'won', 'gameover'.
        """
        if self.game_state != "playing":
            return "idle"

        if self.input_queue:
            self.direction = self.input_queue.popleft()

        head = self.snake[0]
        next_x = head.x + self.direction[0]
        next_y = head.y + self.direction[1]

        if self.wall_mode == "classic":
            if not (0 <= next_x < self.grid_size and 0 <= next_y < self.grid_size):
                self.game_state = "gameover"
                return "gameover"
        else:
            next_x = (next_x + self.grid_size) % self.grid_size
            next_y = (next_y + self.grid_size) % self.grid_size

        next_head = Point(next_x, next_y)
        will_eat = self.food is not None and next_head == self.food

        # If not eating this tick, the tail vacates its cell and is safe to enter.
        collision_body: Iterable[Point] = self.snake if will_eat else self.snake[:-1]
        if next_head in collision_body:
            self.game_state = "gameover"
            return "gameover"

        self.snake.insert(0, next_head)

        if will_eat:
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
                if self.high_score_path is not None:
                    save_high_score(self.high_score_path, self.high_score)

            self.food = self._spawn_food()
            if self.food is None:
                self.won = True
                self.game_state = "gameover"
                return "won"
            return "ate"

        self.snake.pop()
        return "moved"

    def _spawn_food(self) -> Point | None:
        occupied = set(self.snake)
        free_cells = [
            Point(x, y)
            for y in range(self.grid_size)
            for x in range(self.grid_size)
            if Point(x, y) not in occupied
        ]
        if not free_cells:
            return None
        if self._food_chooser is not None:
            return self._food_chooser(free_cells)
        return self._rng.choice(free_cells)

    @staticmethod
    def _is_opposite(dir_a: Direction, dir_b: Direction) -> bool:
        return dir_a[0] == -dir_b[0] and dir_a[1] == -dir_b[1]
