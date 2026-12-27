"""The pictures of a video, for a clip that was cut from one: by their time, in order or not."""

from __future__ import annotations

import time

import numpy as np

from .. import media

FAR = 75  # pictures: a longer way on than this is quicker looked up than read through


class Reader:
    def __init__(self, video: str, wide: int, high: int, rate: int, length: float):
        self.video, self.wide, self.high, self.rate = video, wide, high, rate
        self.last = max(0, int(length * rate) - 1)  # the last picture that has the voice with it
        self._film, self._next, self._held = None, 0, None

    def frame(self, t: float) -> np.ndarray:
        n = min(self.last, max(0, int(t * self.rate + 1e-6)))
        try:
            return self._frame(n, t)
        except media.MediaError:  # a machine that is very busy may not give ffmpeg what it asks for: once more
            if self._film:
                self._film.close()
            self._film = None
            time.sleep(2)
            return self._frame(n, t)

    def _frame(self, n: int, t: float) -> np.ndarray:
        if self._held is not None and n == self._next - 1:
            return self._held
        if self._film is None or n < self._next or n - self._next > FAR:
            if self._film:
                self._film.close()
            self._film, self._next = media.film_from(self.video, self.wide, self.high, self.rate, n / self.rate), n
        while self._next <= n:
            held = self._film.read()
            if held is None:  # it ends a picture or two before it said it would
                if self._held is None:
                    raise media.MediaError(f"{self.video} has no picture at {t:.1f} seconds.")
                self._next = n + 1
                break
            self._held, self._next = np.frombuffer(held, np.uint8).reshape(self.high, self.wide, 3), self._next + 1
        return self._held

    def __del__(self):
        if getattr(self, "_film", None):
            self._film.close()
