# Official slim Python image (small, maintained); 3.12 = the version local runs and CI use.
FROM python:3.12-slim

# Every following path is relative to /app inside the image.
WORKDIR /app

# Dependencies first: this layer is cached and rebuilt only when requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code last: it changes most often, so a code edit reuses the cached install above.
COPY app ./app

# The default SQLite URL is ./data/tasks.db; SQLite creates the file but not its folder, so startup fails without it.
# Run as a non-root user: only data/ belongs to it, so the app code stays read-only for the running process.
RUN useradd --no-create-home appuser && mkdir -p data && chown appuser:appuser data
USER appuser

# Listen on all interfaces (0.0.0.0) so the port published with -p reaches the app; 8000 must match -p.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
