# syntax=docker/dockerfile:1.6

ARG PYTHON_VERSION=3.12

# Stage that provides the uv binary without pulling in an entire toolchain.
FROM ghcr.io/astral-sh/uv:latest AS uv-binary

FROM python:${PYTHON_VERSION}-slim AS base
ARG PYTHON_VERSION
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app

# Copy project metadata and sources once so both installers can reuse them.
COPY pyproject.toml README.md ./
COPY src ./src

# -------- uv-powered runtime --------
FROM base AS uv-runtime
COPY --from=uv-binary /uv /usr/local/bin/uv
ARG PROJECT_EXTRAS=
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install --system .${PROJECT_EXTRAS:+[$PROJECT_EXTRAS]}
ENTRYPOINT ["uv-pyx-demo"]
CMD []

# -------- pip-powered runtime --------
FROM base AS pip-runtime
ARG PROJECT_EXTRAS=
RUN pip install --upgrade pip setuptools wheel
RUN pip install .${PROJECT_EXTRAS:+[$PROJECT_EXTRAS]}
ENTRYPOINT ["uv-pyx-demo"]
CMD []
