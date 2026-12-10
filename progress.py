"""progress.py - tiny terminal progress bar with stages and ETA (no dependencies)."""

import shutil
import sys
import time


def fmt_time(sec):
    sec = max(0, int(sec))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


class Progress:
    def __init__(self, callback=None):
        self.callback = callback
        self.name = ""
        self.total = 0
        self.n = 0
        self.ema = None
        self.t0 = self.last_t = self.last_draw = time.monotonic()
        self.begin = self.t0
        self._open = False

    def _close(self):
        if self._open:
            sys.stdout.write("\n")
            sys.stdout.flush()
            self._open = False

    def stage(self, name, total=0):
        """Start a new stage. total=0 -> just announce it (no bar)."""
        self._close()
        self.name, self.total, self.n, self.ema = name, total, 0, None
        self.t0 = self.last_t = time.monotonic()
        self.last_draw = 0.0
        if self.callback:
            self.callback(name, 0 if total else -1)
        print(f"  \u25b8 {name}" + ("" if total else "..."), flush=True)
        self._open = bool(total)

    def update(self, n, extra=""):
        if not self.total:
            return
        now = time.monotonic()
        if n > self.n:
            dt = (now - self.last_t) / (n - self.n)
            self.ema = dt if self.ema is None else .92 * self.ema + .08 * dt
            self.last_t, self.n = now, n
        if now - self.last_draw < .1 and n < self.total:
            return
        self.last_draw = now
        frac = min(1.0, n / self.total)
        if self.callback:
            self.callback(self.name, int(frac * 100))
        w = 28
        f = int(frac * w)
        bar = "\u2588" * f + "\u2591" * (w - f)
        eta = (self.ema * (self.total - n)) if (self.ema and n >= 3) else None
        speed = (1 / self.ema) if self.ema else 0
        line = (f"    {bar} {frac * 100:5.1f}%  {n}/{self.total}  {speed:4.1f}/s  "
                f"elapsed {fmt_time(now - self.t0)}  ETA {fmt_time(eta) if eta is not None else '--:--'}  {extra}")
        cols = shutil.get_terminal_size((110, 20)).columns
        sys.stdout.write("\r" + line[:cols - 1].ljust(cols - 1))
        sys.stdout.flush()

    def finish(self, message=""):
        self._close()
        if self.callback:
            self.callback(message or self.name, 100)
        if message:
            print(f"  {message}  (total {fmt_time(time.monotonic() - self.begin)})", flush=True)
