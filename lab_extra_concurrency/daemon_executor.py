import asyncio
import logging
from collections.abc import Awaitable
from concurrent.futures import Future
from threading import Event, Thread
from typing import Any, Self

from .task_pool_executor import TaskPoolExecutor


class DaemonTaskExecutor:
    def __init__(self, max_active_tasks: int = 2):
        self.max_active_tasks = max_active_tasks

    def _run_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.call_soon(self._started.set)
        self.loop.run_forever()

    def __enter__(self) -> Self:
        # Здесь вам необходимо создать поток и запустить его
        # Вы должны создать цикл событий и дать ему старт внутри потока, в который будут отсылаться задачи (корутины)
        # Фоновое выполнение цикла событий будет держать поток в работе
        # Используем также TaskPoolExecutor, ограничивая количество активных задач
        logging.info("DaemonTaskExecutor is starting...")

        self.loop = asyncio.new_event_loop()
        self.task_pool_executor = TaskPoolExecutor(self.loop, self.max_active_tasks)

        self._started = Event()

        self.thread = Thread(target=self._run_loop, name="DaemonThread", daemon=True)
        self.thread.start()
        self._started.wait()
        logging.info("DaemonTaskExecutor is started")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        # Здесь вам нужно запросить остановку цикла событий. Ну и дождаться остановки потока конечно!
        logging.info("DaemonTaskExecutor is stopping...")

        self.loop.call_soon_threadsafe(self.loop.stop)
        self.thread.join()
        self.loop.close()

        logging.info("DaemonTaskExecutor is stopped")

    def submit(self, task: Awaitable[Any]) -> Future[Any]:
        future: Future = self.task_pool_executor.submit(task)
        return future
