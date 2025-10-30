"""
Utility helpers for introducing human-like pauses during automated flows.

Phase-1 goal: provide reusable coroutines and synchronous helpers that pick
randomized wait intervals within configurable ranges, emulating real tester
behavior while keeping automation deterministic enough for QA.
"""

from __future__ import annotations

import asyncio
import random
import time
from typing import Tuple

DEFAULT_RANGE: Tuple[float, float] = (5.0, 60.0)


def choose_delay(min_seconds: float = DEFAULT_RANGE[0], max_seconds: float = DEFAULT_RANGE[1]) -> float:
    """
    Pick a random floating-point delay between the provided bounds.

    Raises ValueError when min >= max to prevent logical errors in callers.
    """
    if min_seconds >= max_seconds:
        raise ValueError("min_seconds must be strictly less than max_seconds.")
    return random.uniform(min_seconds, max_seconds)


async def human_delay(min_seconds: float = DEFAULT_RANGE[0], max_seconds: float = DEFAULT_RANGE[1]) -> None:
    """
    Awaitable helper that sleeps asynchronously for a random interval.
    """
    await asyncio.sleep(choose_delay(min_seconds, max_seconds))


def blocking_delay(min_seconds: float = DEFAULT_RANGE[0], max_seconds: float = DEFAULT_RANGE[1]) -> float:
    """
    Synchronous variant used when coroutine context is unavailable.

    Returns the actual delay duration so callers can log or assert it.
    """
    duration = choose_delay(min_seconds, max_seconds)
    time.sleep(duration)
    return duration
