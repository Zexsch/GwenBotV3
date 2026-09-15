"""Helpers to connect to the database."""

import logging
from collections.abc import Awaitable, Callable
from contextvars import ContextVar, Token
from functools import wraps
from types import TracebackType
from typing import Concatenate, cast

from sqlalchemy.ext.asyncio import AsyncSession

from gwenbotv3.database.engine import async_session as _session_factory

_current_session: ContextVar[AsyncSession | None] = ContextVar(
    "_current_session", default=None
)
logger = logging.getLogger(__name__)


class _DatabaseConnector:
    """Async context manager to start a database session.

    Uses the shared engine's connection pool (see database/engine.py).
    """

    def __init__(self) -> None:
        self._token: Token[AsyncSession | None] | None = None

    async def __aenter__(self) -> AsyncSession:
        # pylint: disable=attribute-defined-outside-init
        self.session = _session_factory()
        self._token = _current_session.set(self.session)
        return self.session

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        _exc_value: BaseException | None,
        _traceback: TracebackType | None,
    ) -> None:
        try:
            if exc_type is None:
                await self.session.commit()
            else:
                logger.error(
                    "Error in Database connection, rolling back. "
                    "<type=%s> <value=%s> <traceback=%s>",
                    exc_type,
                    _exc_value,
                    _traceback,
                )
                await self.session.rollback()
        finally:
            await self.session.close()
            if self._token is not None:
                _current_session.reset(self._token)


def connect[Self, **P, R](
    func: Callable[Concatenate[Self, AsyncSession, P], Awaitable[R]],
) -> Callable[Concatenate[Self, P], Awaitable[R]]:
    """Injects an asynchronous database session into a decorated method.

    Use as a decorator on every method that needs access to the database.
    This will automatically inject an SQLAlchemy Async session as the
    second positional argument, right after Self. As it is an async session,
    the function to be decorated must also be async.
    Always use this decorator instead of manually creating sessions.

    Parameters
    ----------
    func : Callable[Concatenate[Self, AsyncSession, P], Awaitable[R]]
        An async method requiring an ``AsyncSession`` argument after ``self``.

    Returns
    -------
    Callable[Concatenate[Self, P], Awaitable[R]]
        The decorated function, but with an SQLAlchemy Async Session injected.
    """

    @wraps(func)
    async def wrapper(self: Self, *args: P.args, **kwargs: P.kwargs) -> R:
        session = _current_session.get()
        if session is not None:
            return await func(self, session, *args, **kwargs)

        async with _DatabaseConnector() as session:
            return await func(self, session, *args, **kwargs)

    return cast(Callable[Concatenate[Self, P], Awaitable[R]], wrapper)
