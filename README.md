# uv-pyx-implementation-test

A minimal GPU-aware Python project packaged with `uv` that demonstrates how to
run a simple CuPy workload locally and inside Docker. The goal is to benchmark
image build and start-up times when installing dependencies with `uv` versus the
traditional `pip` client that pulls from PyPI.

## Project layout

- `src/uv_pyx_implementation_test/` contains the application package. The
  fallback logic allows the code to execute with NumPy when CuPy is unavailable
  so it can run in CPU-only environments.
- `tests/` holds the PyTest suite that exercises the core functions.
- `Dockerfile` exposes two build targets (`uv-runtime` and `pip-runtime`) so you
  can compare installation strategies.

## Prerequisites

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) installed locally (`pip install uv` or via the
  standalone installer)
- Optional: a CUDA-capable GPU with the matching CuPy wheel (e.g.
  `cupy-cuda12x`). Update the `PROJECT_EXTRAS` build argument if you need a
  different wheel.

## Local development with uv

```bash
uv venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux/macOS
source .venv/bin/activate

uv pip install -e .[dev]
# Install GPU tooling if available
uv pip install .[gpu]
```

Run the CLI demo (defaults to NumPy when CuPy cannot be imported):

```bash
uv run uv-pyx-demo --vector-size 200000 --iterations 10
```

Execute the test suite:

```bash
uv run pytest
```

## Docker builds

The repository ships with a single `Dockerfile` that contains two targets:

- `uv-runtime` uses the standalone uv binary to install dependencies.
- `pip-runtime` uses the stock `pip` client to install from PyPI.

Build both images (requires Docker BuildKit):

```bash
docker build --target uv-runtime -t uv-pyx-demo:uv .
docker build --target pip-runtime -t uv-pyx-demo:pip .
```

Include GPU extras during the build if your environment supports CuPy wheels:

```bash
docker build --target uv-runtime -t uv-pyx-demo:uv-gpu --build-arg PROJECT_EXTRAS=gpu .
```

Run the container:

```bash
docker run --rm uv-pyx-demo:uv --vector-size 200000
```

Repeat with the pip image by changing the tag.

## Benchmark


| Installer | Image tag             | Build time (s) | Cold start (s) | Notes     |
|-----------|-----------------------|----------------|----------------|-----------|
| `uv`      | `uv-pyx-demo:uv`      | Building 8.1s  |                |SIZE: 323MB|
| `pip`     | `uv-pyx-demo:pip`     | Building 20.0s |                |SIZE: 302MB|
| `uv-gpu`  | `uv-pyx-demo:uv-gpu`  | Building 23.9s |                |SIZE: 669MB|
| `pip-gpu` | `uv-pyx-demo:pip-gpu` | Building 49.4s |                |SIZE: 654MB|

## Troubleshooting

- Installing CuPy requires the correct CUDA toolkit. If your GPU setup uses a
  different version, adjust the `gpu` extra inside `pyproject.toml` or build with
  `--build-arg PROJECT_EXTRAS="gpu"` after updating the dependency list.
- When running without CuPy the code falls back to NumPy, which means workloads
  execute on the CPU. This still exercises the same code paths so you can run
  tests in CI environments without GPUs.
