"""Tkinter desktop UI for the Snake game."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk

from snake_logic import (
    CANVAS_SIZE,
    CELL_SIZE,
    COLORS,
    DOWN,
    Direction,
    LEFT,
    RIGHT,
    SnakeGame,
    UP,
)
from snake_sound import SoundPlayer


HIGH_SCORE_FILE = Path(__file__).with_name("highscore.json")

KEY_TO_DIRECTION: dict[str, Direction] = {
    "up": UP,
    "w": UP,
    "down": DOWN,
    "s": DOWN,
    "left": LEFT,
    "a": LEFT,
    "right": RIGHT,
    "d": RIGHT,
}

EYE_OFFSETS: dict[Direction, tuple[tuple[int, int], tuple[int, int]]] = {
    RIGHT: ((16, 7), (16, 17)),
    LEFT: ((8, 7), (8, 17)),
    UP: ((7, 8), (17, 8)),
    DOWN: ((7, 16), (17, 16)),
}


class SnakeApp:
    """Tkinter application wrapping SnakeGame, Canvas rendering, and HUD controls."""

    def __init__(self, root: tk.Tk, high_score_path: Path = HIGH_SCORE_FILE) -> None:
        self.root = root
        self.root.title("Snake – Classic & Wrap")
        self.root.configure(bg=COLORS["bg"])
        self.root.resizable(False, False)

        self.game = SnakeGame(high_score_path=high_score_path)
        self.sound = SoundPlayer()
        self._tick_job: str | None = None

        self._build_ui()
        self._bind_events()
        self._draw_grid()
        self._refresh_hud()
        self._render()

    def _build_ui(self) -> None:
        container = tk.Frame(self.root, bg=COLORS["bg"], padx=16, pady=14)
        container.pack()

        hud = tk.Frame(container, bg=COLORS["hud_bg"], padx=12, pady=8)
        hud.pack(fill=tk.X, pady=(0, 10))

        self.score_var = tk.StringVar()
        self.high_score_var = tk.StringVar()

        tk.Label(
            hud,
            textvariable=self.score_var,
            bg=COLORS["hud_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        tk.Label(
            hud,
            textvariable=self.high_score_var,
            bg=COLORS["hud_bg"],
            fg=COLORS["accent"],
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.RIGHT)

        self.canvas = tk.Canvas(
            container,
            width=CANVAS_SIZE,
            height=CANVAS_SIZE,
            bg=COLORS["bg"],
            highlightthickness=2,
            highlightbackground="#252536",
        )
        self.canvas.pack()

        controls = tk.Frame(container, bg=COLORS["bg"], pady=10)
        controls.pack(fill=tk.X)

        self.mode_btn = tk.Button(
            controls,
            command=self._on_toggle_mode,
            bg=COLORS["hud_bg"],
            fg=COLORS["text"],
            activebackground="#232334",
            activeforeground=COLORS["accent"],
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            takefocus=0,
        )
        self.mode_btn.pack(side=tk.LEFT)

        self.mute_btn = tk.Button(
            controls,
            command=self._on_toggle_mute,
            bg=COLORS["hud_bg"],
            fg=COLORS["text"],
            activebackground="#232334",
            activeforeground=COLORS["accent"],
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            takefocus=0,
        )
        self.mute_btn.pack(side=tk.RIGHT)

        tk.Label(
            container,
            text="Pfeiltasten / WASD: Steuern  •  Leertaste / P: Pause  •  Enter: Neustart",
            bg=COLORS["bg"],
            fg=COLORS["muted_text"],
            font=("Segoe UI", 9),
        ).pack()

    def _bind_events(self) -> None:
        self.root.bind("<KeyPress>", self._on_key_press)
        self.root.focus_force()

    def _on_key_press(self, event: tk.Event) -> None:
        key = event.keysym.lower()

        if key in KEY_TO_DIRECTION:
            was_start = self.game.game_state == "start"
            accepted = self.game.queue_direction(KEY_TO_DIRECTION[key])
            if was_start and accepted:
                self._schedule_next_tick()
                self._render()
            return

        if key in ("space", "return"):
            if self.game.game_state in ("start", "gameover"):
                self.game.start()
                self._refresh_hud()
                self._render()
                self._schedule_next_tick()
                return
            if key == "space":
                self._toggle_pause()
                return

        if key == "p":
            self._toggle_pause()
        elif key == "m":
            self._on_toggle_mute()
        elif key == "t":
            self._on_toggle_mode()

    def _toggle_pause(self) -> None:
        if self.game.game_state not in ("playing", "paused"):
            return
        self.game.toggle_pause()
        if self.game.game_state == "playing":
            self._schedule_next_tick()
        else:
            self._cancel_tick()
        self._render()

    def _on_toggle_mode(self) -> None:
        self.game.toggle_wall_mode()
        self._refresh_hud()
        self.root.focus_set()

    def _on_toggle_mute(self) -> None:
        self.sound.toggle_mute()
        self._refresh_hud()
        self.root.focus_set()

    def _cancel_tick(self) -> None:
        if self._tick_job is not None:
            self.root.after_cancel(self._tick_job)
            self._tick_job = None

    def _schedule_next_tick(self) -> None:
        self._cancel_tick()
        if self.game.game_state == "playing":
            self._tick_job = self.root.after(self.game.tick_ms, self._on_tick)

    def _on_tick(self) -> None:
        self._tick_job = None
        outcome = self.game.step()

        if outcome == "ate":
            self.sound.play_eat()
        elif outcome == "won":
            self.sound.play_win()
        elif outcome == "gameover":
            self.sound.play_gameover()

        self._refresh_hud()
        self._render()

        if self.game.game_state == "playing":
            self._schedule_next_tick()

    def _refresh_hud(self) -> None:
        self.score_var.set(f"Score: {self.game.score}")
        self.high_score_var.set(f"Highscore: {self.game.high_score}")
        mode_label = "Classic (Wände)" if self.game.wall_mode == "classic" else "Wrap (Durchgleiten)"
        self.mode_btn.config(text=f"Modus: {mode_label}")
        self.mute_btn.config(text="Sound: Aus" if self.sound.muted else "Sound: An")

    def _render(self) -> None:
        self.canvas.delete("dynamic")
        self._draw_food()
        self._draw_snake()
        self._draw_overlay()

    def _draw_grid(self) -> None:
        for y in range(self.game.grid_size):
            for x in range(self.game.grid_size):
                if (x + y) % 2 == 1:
                    x0 = x * CELL_SIZE
                    y0 = y * CELL_SIZE
                    self.canvas.create_rectangle(
                        x0,
                        y0,
                        x0 + CELL_SIZE,
                        y0 + CELL_SIZE,
                        fill=COLORS["grid_alt"],
                        outline="",
                        tags=("grid",),
                    )

    def _draw_food(self) -> None:
        if self.game.food is None:
            return
        pad = 4
        x0 = self.game.food.x * CELL_SIZE + pad
        y0 = self.game.food.y * CELL_SIZE + pad
        x1 = (self.game.food.x + 1) * CELL_SIZE - pad
        y1 = (self.game.food.y + 1) * CELL_SIZE - pad
        self.canvas.create_oval(
            x0,
            y0,
            x1,
            y1,
            fill=COLORS["food"],
            outline="",
            tags=("dynamic",),
        )

    def _draw_snake(self) -> None:
        for index, segment in enumerate(self.game.snake):
            is_head = index == 0
            pad = 1 if is_head else 2
            x0 = segment.x * CELL_SIZE + pad
            y0 = segment.y * CELL_SIZE + pad
            x1 = (segment.x + 1) * CELL_SIZE - pad
            y1 = (segment.y + 1) * CELL_SIZE - pad
            fill = COLORS["snake_head"] if is_head else COLORS["snake_body"]
            self.canvas.create_rectangle(
                x0, y0, x1, y1, fill=fill, outline="", tags=("dynamic",)
            )

        if self.game.snake:
            head = self.game.snake[0]
            hx = head.x * CELL_SIZE
            hy = head.y * CELL_SIZE
            for ox, oy in EYE_OFFSETS[self.game.direction]:
                cx = hx + ox
                cy = hy + oy
                self.canvas.create_oval(
                    cx - 2.5,
                    cy - 2.5,
                    cx + 2.5,
                    cy + 2.5,
                    fill=COLORS["snake_eye"],
                    outline="",
                    tags=("dynamic",),
                )

    def _draw_overlay(self) -> None:
        state = self.game.game_state
        if state == "playing":
            return

        cx = CANVAS_SIZE // 2
        cy = CANVAS_SIZE // 2

        self.canvas.create_rectangle(
            60,
            cy - 85,
            CANVAS_SIZE - 60,
            cy + 85,
            fill=COLORS["overlay_bg"],
            outline=COLORS["accent"] if state != "gameover" else COLORS["danger"],
            width=2,
            tags=("dynamic",),
        )

        if state == "start":
            title = "SNAKE"
            subtitle = "Pfeiltasten / WASD oder Leertaste zum Starten"
            detail = "Modus unten umschaltbar: Classic vs. Wrap"
            title_color = COLORS["accent"]
        elif state == "paused":
            title = "PAUSE"
            subtitle = "P oder Leertaste zum Fortsetzen"
            detail = f"Aktueller Score: {self.game.score}"
            title_color = COLORS["accent"]
        else:
            title = "GEWONNEN!" if self.game.won else "GAME OVER"
            subtitle = f"Score: {self.game.score}   •   Highscore: {self.game.high_score}"
            detail = "Enter oder Leertaste für Neustart"
            title_color = COLORS["accent"] if self.game.won else COLORS["danger"]

        self.canvas.create_text(
            cx,
            cy - 34,
            text=title,
            fill=title_color,
            font=("Segoe UI", 22, "bold"),
            tags=("dynamic",),
        )
        self.canvas.create_text(
            cx,
            cy + 8,
            text=subtitle,
            fill=COLORS["text"],
            font=("Segoe UI", 11, "bold"),
            tags=("dynamic",),
        )
        self.canvas.create_text(
            cx,
            cy + 42,
            text=detail,
            fill=COLORS["muted_text"],
            font=("Segoe UI", 10),
            tags=("dynamic",),
        )


def main() -> None:
    root = tk.Tk()
    SnakeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
