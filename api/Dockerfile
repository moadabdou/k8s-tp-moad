FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ARG APP_VERSION=1.0
ENV APP_VERSION=${APP_VERSION} PYTHONUNBUFFERED=1
USER 1000
CMD ["gunicorn", "-b", "0.0.0.0:8000", "--threads", "2", "--access-logfile", "-", "app:app"]
