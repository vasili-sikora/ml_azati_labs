import asyncio
import logging
from concurrent.futures import Future
from threading import current_thread, main_thread
from typing import Any

import numpy as np

from .daemon_executor import DaemonTaskExecutor

task_threads = []


async def busy_task(task_id: int):
    task_threads.append(current_thread())
    logging.info(f"Task {task_id} executing in {current_thread().name}...")
    await asyncio.sleep(2 + np.random.randint(3, 5))

    if np.random.rand() < 0.2:
        raise Exception(f"Task {task_id} failed")

    logging.info(f"Task {task_id} successfully finished")
    return "KEK"


def test_daemon_executor():
    main_thread = current_thread()
    task_threads.clear()

    with DaemonTaskExecutor(max_active_tasks=3) as executor:
        futures = [executor.submit(busy_task(task_id)) for task_id in range(10)]

        for task_id, future in enumerate(futures):
            while True:
                try:
                    result = future.result(timeout=1)
                except TimeoutError:
                    logging.info(
                        "Waiting for task %s from %s",
                        task_id,
                        current_thread().name,
                    )
                except Exception:
                    logging.exception("Task %s failed", task_id)
                    break
                else:
                    logging.info("Result of task %s: %s", task_id, result)
                    assert result == "KEK"
                    break

    assert len(task_threads) == 10
    assert all(thread is not main_thread for thread in task_threads)


if __name__ == "__main__":
    test_daemon_executor()
