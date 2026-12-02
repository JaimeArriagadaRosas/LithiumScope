"""Scoped synchronous progress events, independent of terminal presentation."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass

_listener = ContextVar("progress_listener", default=None)
_current = ContextVar("progress_stage", default=None)


@dataclass
class Stage:
    name: str
    detail: str = ""
    warning: bool = False
    completed: int | None = None
    total: int | None = None

    def update(self, detail, *, completed=None, total=None):
        self.detail = str(detail)
        self.completed, self.total = completed, total
        _emit("update", self)

    def finish(self, detail="", *, warning=False):
        self.detail = str(detail)
        self.warning = warning


def _emit(state, stage):
    listener = _listener.get()
    if listener is not None:
        listener(state, stage)


@contextmanager
def observe_progress(listener, *, if_absent=False):
    if if_absent and _listener.get() is not None:
        yield
        return
    token = _listener.set(listener)
    try:
        yield
    finally:
        _listener.reset(token)


@contextmanager
def progress_stage(name, detail=""):
    stage = Stage(name, detail)
    token = _current.set(stage)
    try:
        _emit("start", stage)
        yield stage
    except BaseException:
        _emit("error", stage)
        raise
    else:
        _emit("warning" if stage.warning else "complete", stage)
    finally:
        _current.reset(token)


def update_progress(detail, *, completed=None, total=None):
    stage = _current.get()
    if stage is not None:
        stage.update(detail, completed=completed, total=total)
