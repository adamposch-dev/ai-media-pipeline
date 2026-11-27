FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY src ./src
COPY tests ./tests
COPY cli.py .

CMD ["python", "cli.py", "demo", "--out", "/app/output"]
