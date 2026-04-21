FROM python:3.11-slim

WORKDIR /app

COPY services/presentation/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY services/presentation /app/services/presentation
COPY background.jpeg /app/services/presentation/static/background.jpeg

ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=services.presentation.app

CMD ["python", "-m", "services.presentation.app"]
