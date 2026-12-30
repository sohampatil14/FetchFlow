FROM python:3.13-slim

ENV UV_LINK_MODE=copy \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY src ./src
COPY assets/configs ./assets/configs

RUN pip install --no-cache-dir uv \
    && uv sync --frozen --no-dev --no-install-project \
    && uv run playwright install --with-deps firefox \
    && rm -rf /root/.cache/uv

ENTRYPOINT ["uv", "run", "python", "src/main.py"]
