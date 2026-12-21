# アプリのイメージ。Angular のビルド成果物と FastAPI を 1 つにまとめる(ADR-0003、ADR-0013)。
# ビルドの文脈はリポジトリのルート: docker build -f container/Dockerfile .

FROM node:22.24.0-bookworm-slim AS frontend
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npx ng build

FROM python:3.13.18-slim-bookworm AS runtime
COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY backend/src ./src
RUN uv sync --locked --no-dev
# FastAPI はアプリのパッケージの隣の static/ を返す(backend/src/app/main.py)
COPY --from=frontend /src/dist/frontend/browser ./src/app/static

# root 以外で動かし、1024 未満のポートを使わない(ADR-0014)
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
USER 10001
EXPOSE 8080
CMD ["/app/.venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
