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
ARG PRIMARY_INDEX_URL=
ARG EXTRA_INDEX_URL=
RUN --mount=type=cache,target=/root/.cache/uv /bin/sh -c "set -e; \
    FLAGS=''; \
    if [ -n \"$PRIMARY_INDEX_URL\" ]; then FLAGS=\"$FLAGS --index-url $PRIMARY_INDEX_URL\"; fi; \
    if [ -n \"$EXTRA_INDEX_URL\" ]; then FLAGS=\"$FLAGS --extra-index-url $EXTRA_INDEX_URL\"; fi; \
    uv pip install --system $FLAGS .${PROJECT_EXTRAS:+[$PROJECT_EXTRAS]};"
ENTRYPOINT ["uv-pyx-demo"]
CMD []

# -------- pip-powered runtime --------
FROM base AS pip-runtime
ARG PROJECT_EXTRAS=
ARG PRIMARY_INDEX_URL=
ARG EXTRA_INDEX_URL=
RUN pip install --upgrade pip setuptools wheel
RUN /bin/sh -c "set -e; \
    FLAGS=''; \
    if [ -n \"$PRIMARY_INDEX_URL\" ]; then FLAGS=\"$FLAGS --index-url $PRIMARY_INDEX_URL\"; fi; \
    if [ -n \"$EXTRA_INDEX_URL\" ]; then FLAGS=\"$FLAGS --extra-index-url $EXTRA_INDEX_URL\"; fi; \
    pip install $FLAGS .${PROJECT_EXTRAS:+[$PROJECT_EXTRAS]};"
ENTRYPOINT ["uv-pyx-demo"]
CMD []
