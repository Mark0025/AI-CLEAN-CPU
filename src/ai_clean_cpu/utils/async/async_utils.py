"""
Async utilities with proper error handling and cancellation.
"""

import asyncio
import logging
import signal
from collections.abc import Callable, Coroutine
from contextlib import asynccontextmanager, suppress
from typing import Any, TypeVar

from ai_clean_cpu.models.data_models import ProgressUpdate

T = TypeVar("T")
logger = logging.getLogger(__name__)


class AsyncTaskManager:
    """Manages async tasks with proper cancellation and error handling."""

    def __init__(self, max_workers: int = 6):
        self.max_workers = max_workers
        self.semaphore = asyncio.Semaphore(max_workers)
        self.tasks: list[asyncio.Task] = []
        self.cancelled = False

    async def run_with_semaphore(self, coro: Coroutine[Any, Any, T]) -> T:
        """Run coroutine with semaphore limiting."""
        async with self.semaphore:
            if self.cancelled:
                raise asyncio.CancelledError("Task manager was cancelled")
            return await coro

    async def gather_with_cancellation(
        self, *coros: Coroutine[Any, Any, Any]
    ) -> list[Any]:
        """Gather coroutines with proper cancellation handling."""
        tasks = [asyncio.create_task(coro) for coro in coros]
        self.tasks.extend(tasks)

        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            return results
        except asyncio.CancelledError:
            logger.info("Tasks cancelled, cleaning up...")
            self.cancelled = True
            # Cancel all tasks
            for task in tasks:
                if not task.done():
                    task.cancel()
            # Wait for cancellation to complete
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
        finally:
            # Remove completed tasks
            self.tasks = [t for t in self.tasks if not t.done()]

    def cancel_all(self):
        """Cancel all running tasks."""
        self.cancelled = True
        for task in self.tasks:
            if not task.done():
                task.cancel()

    async def cleanup(self):
        """Clean up all tasks."""
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)
            self.tasks.clear()


@asynccontextmanager
async def safe_async_operation(operation_name: str):
    """Context manager for safe async operations with proper cleanup."""
    logger.info(f"Starting {operation_name}")
    task_manager = AsyncTaskManager()

    try:
        yield task_manager
    except KeyboardInterrupt:
        logger.info(f"{operation_name} interrupted by user")
        task_manager.cancel_all()
        raise
    except Exception as e:
        logger.error(f"Error in {operation_name}: {e}")
        task_manager.cancel_all()
        raise
    finally:
        await task_manager.cleanup()
        logger.info(f"Completed {operation_name}")


async def run_with_progress(
    coros: list[Coroutine[Any, Any, Any]],
    progress_callback: Callable[[ProgressUpdate], None] | None = None,
) -> list[Any]:
    """Run coroutines with progress tracking and proper error handling."""

    async def run_single(coro: Coroutine[Any, Any, Any], index: int) -> Any:
        """Run single coroutine with progress update."""
        try:
            result = await coro
            if progress_callback:
                progress = ProgressUpdate(
                    current_task=f"Processing item {index + 1}",
                    progress=(index + 1) / len(coros),
                    items_processed=index + 1,
                    total_items=len(coros),
                )
                progress_callback(progress)
            return result
        except asyncio.CancelledError:
            logger.info(f"Task {index} cancelled")
            raise
        except Exception as e:
            logger.error(f"Error in task {index}: {e}")
            raise

    # Create tasks with progress tracking
    tasks = [run_single(coro, i) for i, coro in enumerate(coros)]

    # Run with proper cancellation handling
    try:
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    except KeyboardInterrupt:
        logger.info("Operation cancelled by user")
        # Cancel all tasks
        for task in tasks:
            if not task.done():
                task.cancel()
        # Wait for cancellation
        await asyncio.gather(*tasks, return_exceptions=True)
        raise


def create_safe_loop() -> asyncio.AbstractEventLoop:
    """Create a new event loop with proper configuration."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # Set up proper signal handling
    if hasattr(loop, "add_signal_handler"):
        with suppress(NotImplementedError, OSError):
            loop.add_signal_handler(
                signal.SIGINT, lambda: asyncio.create_task(handle_sigint(loop))
            )

    return loop


async def handle_sigint(loop: asyncio.AbstractEventLoop):
    """Handle SIGINT gracefully."""
    logger.info("Received SIGINT, cancelling all tasks...")

    # Cancel all running tasks
    tasks = [t for t in asyncio.all_tasks(loop) if not t.done()]
    for task in tasks:
        task.cancel()

    # Wait for tasks to complete cancellation
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

    logger.info("All tasks cancelled, shutting down...")
    loop.stop()
