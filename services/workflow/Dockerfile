FROM python:3.11-slim

WORKDIR /app

COPY services/workflow/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY services /app/services
COPY functions /app/functions

ENV PYTHONUNBUFFERED=1

CMD ["python", "-m", "services.workflow.app"]
