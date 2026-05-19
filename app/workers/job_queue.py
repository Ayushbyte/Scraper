from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, asdict
from threading import Lock
from typing import Any, Callable, Dict
from uuid import uuid4

from app.core.settings import settings
from app.storage.filesystem import read_job_payload, save_job_payload


@dataclass
class JobState:
    job_id: str
    status: str
    result: Any = None
    error: str | None = None


class JobQueue:
    def __init__(self) -> None:
        self.executor = ThreadPoolExecutor(max_workers=settings.job_workers)
        self._states: Dict[str, JobState] = {}
        self._lock = Lock()

    def submit(self, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> JobState:
        job_id = uuid4().hex
        state = JobState(job_id=job_id, status="queued")
        with self._lock:
            self._states[job_id] = state
        save_job_payload(job_id, asdict(state))
        future = self.executor.submit(fn, *args, **kwargs)
        future.add_done_callback(lambda f, job_id=job_id: self._on_done(job_id, f))
        return state

    def _on_done(self, job_id: str, future: Future) -> None:
        with self._lock:
            state = self._states.get(job_id) or JobState(job_id=job_id, status="running")
            state.status = "running"
            self._states[job_id] = state
        try:
            result = future.result()
            state.status = "completed"
            state.result = result
        except Exception as exc:  # pragma: no cover
            state.status = "failed"
            state.error = str(exc)
        with self._lock:
            self._states[job_id] = state
        save_job_payload(job_id, asdict(state))

    def get(self, job_id: str) -> JobState | None:
        with self._lock:
            state = self._states.get(job_id)
        if state:
            return state
        persisted = read_job_payload(job_id)
        if not persisted:
            return None
        return JobState(**persisted)


job_queue = JobQueue()

