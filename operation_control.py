"""Cooperative pause/cancel checkpoints for GUI background work."""

from __future__ import annotations

import threading


class OperationCancelled(BaseException):
    """Raised at safe checkpoints when the user cancels an operation."""


class OperationControl:
    def __init__(self):
        self._resume = threading.Event()
        self._resume.set()
        self._cancel = threading.Event()

    @property
    def paused(self) -> bool:
        return not self._resume.is_set() and not self._cancel.is_set()

    def pause(self) -> None:
        self._resume.clear()

    def resume(self) -> None:
        self._resume.set()

    def cancel(self) -> None:
        self._cancel.set()
        self._resume.set()

    def checkpoint(self) -> None:
        if self._cancel.is_set():
            raise OperationCancelled()
        while not self._resume.wait(0.1):
            if self._cancel.is_set():
                raise OperationCancelled()
        if self._cancel.is_set():
            raise OperationCancelled()
