import asyncio
import logging
from collections import namedtuple
from collections.abc import Coroutine
from concurrent.futures import Future
from queue import Queue
from typing import Any

QueueItem = namedtuple("QueueItem", ["coroutine", "future"])


class TaskPoolExecutor:
    def __init__(self, loop: asyncio.AbstractEventLoop, max_active_tasks: int = 2):
        self.loop = loop
        self.max_active_tasks = max_active_tasks
        self._semaphore = asyncio.Semaphore(max_active_tasks)

    async def _run_limited(self, coroutine: Coroutine) -> Any:
        async with self._semaphore:
            return await coroutine

    def submit(self, coroutine: Coroutine) -> Future:
        # Планирует выполнение задачи в пуле и возвращает объект Future, ассоциированный с этой задачей
        return asyncio.run_coroutine_threadsafe(self._run_limited(coroutine), self.loop)
