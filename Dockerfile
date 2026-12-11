FROM python:3.13-slim

WORKDIR /app

RUN pip install uv

COPY . .

RUN uv sync --no-dev

CMD ["uv", "run", "--no-dev", "uvicorn", "app.fast_api:app", "--host", "0.0.0.0", "--port", "8000"]