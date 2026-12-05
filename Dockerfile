# Tests run in CI, not here
FROM python:3.14-slim
WORKDIR /app
RUN pip install --no-cache-dir uv==0.11.25
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY app app
COPY migrations migrations
COPY clients.json .
RUN useradd --uid 10001 --no-create-home app
# yoyo needs a user name, also when Compose runs another uid
ENV USER=app
USER app
EXPOSE 8083
CMD [".venv/bin/uvicorn", "--factory", "app.main:create_app_from_env", "--host", "0.0.0.0", "--port", "8083"]
