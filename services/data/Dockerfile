FROM python:3.11-slim

WORKDIR /app

COPY services/data/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY services/data /app/services/data

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "services.data.app"]
