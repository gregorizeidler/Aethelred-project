FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc g++ libpq-dev curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

ENV POETRY_VERSION=1.8.3
RUN pip install --no-cache-dir "poetry==$POETRY_VERSION"

# Copy entire project into /app
COPY . /app

RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi

ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "app.main"]
