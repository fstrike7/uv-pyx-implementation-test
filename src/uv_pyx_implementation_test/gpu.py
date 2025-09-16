"""GPU-aware computation helpers using CuPy when available.

The module falls back to NumPy if CuPy (and therefore a compatible GPU stack)
are not installed. This allows local development and CI to exercise logic
without requiring a GPU while still making it easy to switch to the GPU path.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable
import time

try:  # pragma: no cover - import side effects only
    import cupy as xp  # type: ignore
    BACKEND = "cupy"
except ImportError:  # pragma: no cover - executed when CuPy is missing
    import numpy as xp  # type: ignore
    BACKEND = "numpy"


@dataclass(slots=True)
class SimulationResult:
    """Simple container capturing performance outcome for a run."""

    backend: str
    vector_size: int
    elapsed_seconds: float
    checksum: float


def backend_name() -> str:
    """Return the active array API backend name."""

    return BACKEND


def _ensure_array(values: Iterable[float]) -> Any:
    """Convert an iterable of floats to the backend array type."""

    return xp.asarray(list(values), dtype=xp.float32)


def vector_add(left: Iterable[float], right: Iterable[float]) -> list[float]:
    """Add two vectors using the active backend and return a Python list."""

    left_arr = _ensure_array(left)
    right_arr = _ensure_array(right)
    result = left_arr + right_arr

    if BACKEND == "cupy":  # synchronize GPU work before converting
        xp.cuda.Stream.null.synchronize()
        return xp.asnumpy(result).tolist()
    return result.tolist()


def run_simulation(vector_size: int = 100_000, iterations: int = 5) -> SimulationResult:
    """
    Run a simple workload repeatedly and measure execution time.

    The workload squares and normalizes a ramp vector. When running with CuPy
    this work is carried out on the GPU; with NumPy it executes on the CPU.
    """

    if vector_size <= 0:
        raise ValueError("vector_size must be positive")
    if iterations <= 0:
        raise ValueError("iterations must be positive")

    vector = xp.linspace(0.0, 1.0, vector_size, dtype=xp.float32)

    start = time.perf_counter()
    work = vector
    for _ in range(iterations):
        work = xp.sqrt(work * work + 1.0)
    total = xp.sum(work)
    if BACKEND == "cupy":
        xp.cuda.Stream.null.synchronize()
        checksum = float(total.get())
    else:
        checksum = float(total)
    elapsed = time.perf_counter() - start

    return SimulationResult(
        backend=BACKEND,
        vector_size=vector_size,
        elapsed_seconds=elapsed,
        checksum=checksum,
    )
