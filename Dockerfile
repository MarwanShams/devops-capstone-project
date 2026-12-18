# The IBM training lab uses Python 3.9 and legacy nose dependencies.
# This configuration is for the isolated course project, not production.
FROM python:3.9-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY service ./service

# OpenShift commonly selects an arbitrary non-root UID in group zero.
RUN chgrp -R 0 /app && chmod -R g=u /app
USER 1001
EXPOSE 8080
CMD ["gunicorn", "--workers", "1", "--bind", "0.0.0.0:8080", "--access-logfile", "-", "service:app"]
