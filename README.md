# uv-pyx-implementation-test

A minimal GPU-aware Python project packaged with `uv` that demonstrates how to
run a simple CuPy workload locally and inside Docker. The goal is to benchmark
image build and start-up times when installing dependencies with `uv` versus the
traditional `pip` client that pulls from PyPI, and now the beta
[`pyx`](https://astral.sh/blog/pyx) registry backend for uv.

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
- Optional: access to the hosted pyx beta or a self-hosted pyx registry if you
  want to compare against PyPI.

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

### Using uv with pyx locally

If your pyx organization exposes a Simple API endpoint (for example
`https://org.pyx.dev/simple`) and requires a token, pass it directly to `uv pip`:

```bash
PYX_URL="https://<token>@org.pyx.dev/simple"
uv pip install --index-url "$PYX_URL" -e .[dev]
uv pip install --index-url "$PYX_URL" .[gpu]
```

You can also export `PIP_INDEX_URL` before running `uv pip` so the flag is picked
up automatically.

## Docker builds

The repository ships with a single `Dockerfile` that contains two targets:

- `uv-runtime` uses the standalone uv binary to install dependencies.
- `pip-runtime` uses the stock `pip` client to install from PyPI.

Both targets accept optional build arguments so you can benchmark pyx (or another
private index):

- `PRIMARY_INDEX_URL` - passed to `--index-url`.
- `EXTRA_INDEX_URL` - passed to `--extra-index-url`.
- `PROJECT_EXTRAS` - install extras, e.g. `gpu`.

Build both images (requires Docker BuildKit):

```bash
docker build --target uv-runtime -t uv-pyx-demo:uv .
docker build --target pip-runtime -t uv-pyx-demo:pip .
```

Benchmark pyx by pointing the builds at your registry:

```bash
# Replace <token>@org.pyx.dev/simple with the endpoint your account provides
docker build \
  --target uv-runtime \
  --build-arg PRIMARY_INDEX_URL=https://<token>@org.pyx.dev/simple \
  -t uv-pyx-demo:uv-pyx .

docker build \
  --target pip-runtime \
  --build-arg PRIMARY_INDEX_URL=https://<token>@org.pyx.dev/simple \
  -t uv-pyx-demo:pip-pyx .
```

Include GPU extras during the build if your environment supports CuPy wheels:

```bash
docker build --target uv-runtime -t uv-pyx-demo:uv-gpu --build-arg PROJECT_EXTRAS=gpu .
```

Run the container:

```bash
docker run --rm uv-pyx-demo:uv --vector-size 200000
```

Repeat with the pip or pyx-tagged images by changing the tag.

## Benchmark template

Populate the table below with your own measurements (e.g. from `docker build`
and `docker run` output).

| Installer | Image tag             | Build time (s) | Cold start (s) | Notes |
|-----------|-----------------------|----------------|----------------|-------|
| `uv`      | `uv-pyx-demo:uv`      |                |                |       |
| `uv+pyx`  | `uv-pyx-demo:uv-pyx`  |                |                |       |
| `pip`     | `uv-pyx-demo:pip`     |                |                |       |
| `pip+pyx` | `uv-pyx-demo:pip-pyx` |                |                |       |
| `uv-gpu`  | `uv-pyx-demo:uv-gpu`  |                |                |       |
| `pip-gpu` | `uv-pyx-demo:pip-gpu` |                |                |       |

## Troubleshooting

- Installing CuPy requires the correct CUDA toolkit. If your GPU setup uses a
  different version, adjust the `gpu` extra inside `pyproject.toml` or build with
  `--build-arg PROJECT_EXTRAS="gpu"` after updating the dependency list.
- When running without CuPy the code falls back to NumPy, which means workloads
  execute on the CPU. This still exercises the same code paths so you can run
  tests in CI environments without GPUs.
- If Docker builds fail against a pyx endpoint, confirm your token uses the
  Simple API format (`https://<token>@host/simple`) and that the host is
  reachable from your network.
