"""A slow account lock release, and a request cancelled while it runs."""

import asyncio
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from threading import Event
from time import monotonic

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy import Engine, event


@dataclass(frozen=True)
class SlowLockRelease:
    """Once armed, the next shared lock release waits until it may finish."""

    armed: Event = field(default_factory=Event)
    started: Event = field(default_factory=Event)
    finish: Event = field(default_factory=Event)


@contextmanager
def slow_account_lock_release() -> Generator[SlowLockRelease]:
    # Every engine: the application releases the lock on a pool of its own.
    release = SlowLockRelease()

    def hold(_connection: object, _cursor: object, statement: str, *_: object) -> None:
        if release.armed.is_set() and 'pg_advisory_unlock_shared' in statement:
            release.armed.clear()
            release.started.set()
            # Bounded, so a blocked event loop fails the test instead of hanging.
            release.finish.wait(timeout=3)

    event.listen(Engine, 'before_cursor_execute', hold)
    try:
        yield release
    finally:
        release.finish.set()
        event.remove(Engine, 'before_cursor_execute', hold)


async def cancel_during_lock_release(
    app: FastAPI, headers: dict[str, str], url: str, release: SlowLockRelease
) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url='http://test', headers=headers
    ) as http:
        request = asyncio.create_task(http.get(url))
        assert await asyncio.to_thread(release.started.wait, 4), 'nothing was released'
        started = monotonic()
        request.cancel()
        await asyncio.sleep(0.2)
        assert monotonic() - started < 1.5, 'the event loop was blocked'
        assert not request.done(), 'the lock release was abandoned'
        release.finish.set()
        with pytest.raises(asyncio.CancelledError):
            await request
