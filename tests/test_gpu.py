import math

import pytest

from uv_pyx_implementation_test import gpu


def test_backend_name_known():
    assert gpu.backend_name() in {"cupy", "numpy"}


def test_vector_add_matches_python_sum():
    left = [1.0, 2.0, 3.5]
    right = [0.5, -2.0, 4.5]
    result = gpu.vector_add(left, right)
    assert result == pytest.approx([1.5, 0.0, 8.0])


def test_run_simulation_returns_expected_shape():
    sim_result = gpu.run_simulation(vector_size=10, iterations=2)
    assert sim_result.backend == gpu.backend_name()
    assert sim_result.vector_size == 10
    assert math.isfinite(sim_result.elapsed_seconds)
    assert math.isfinite(sim_result.checksum)


def test_run_simulation_validates_arguments():
    with pytest.raises(ValueError):
        gpu.run_simulation(vector_size=0)
    with pytest.raises(ValueError):
        gpu.run_simulation(iterations=0)
