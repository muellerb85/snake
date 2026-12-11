"""Non-blocking retro sound effects using the Python standard library."""

from __future__ import annotations

import queue
import threading

try:
    import winsound
except ImportError:  # pragma: no cover - non-Windows fallback
    winsound = None  # type: ignore[assignment]


class SoundPlayer:
    """Plays short non-blocking retro tones on Windows with a mute toggle."""

    def __init__(self, muted: bool = False) -> None:
        self.muted = muted
        self._queue: queue.Queue[list[tuple[int, int]]] = queue.Queue(maxsize=4)
        self._worker = threading.Thread(target=self._run, daemon=True)
        self._worker.start()

    def toggle_mute(self) -> bool:
        """Toggle mute state and return the updated boolean."""
        self.muted = not self.muted
        return self.muted

    def play_eat(self) -> None:
        """Play a short upbeat chirp when eating food."""
        self._enqueue([(680, 45), (920, 55)])

    def play_gameover(self) -> None:
        """Play a descending tone sequence on game over."""
        self._enqueue([(420, 90), (300, 110), (200, 160)])

    def play_win(self) -> None:
        """Play an ascending triad when the board is cleared."""
        self._enqueue([(523, 80), (659, 80), (784, 140)])

    def _enqueue(self, tones: list[tuple[int, int]]) -> None:
        if self.muted or winsound is None:
            return
        try:
            self._queue.put_nowait(tones)
        except queue.Full:
            pass

    def _run(self) -> None:
        while True:
            tones = self._queue.get()
            if self.muted or winsound is None:
                continue
            for freq, duration_ms in tones:
                try:
                    winsound.Beep(freq, duration_ms)
                except RuntimeError:
                    break
