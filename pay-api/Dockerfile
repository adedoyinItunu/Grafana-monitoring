FROM python:3.11-slim

WORKDIR /app

# Install Python deps first so layer caches well
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app
COPY app.py .

EXPOSE 5000

# --access-logfile - writes Apache-style access logs to stdout, which Alloy
# then ships to Loki for "request log" dashboards.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", \
     "--access-logfile", "-", "app:app"]
