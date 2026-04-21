from __future__ import annotations

import os
import threading

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://localhost:5002")
SUBMISSION_EVENT_FUNCTION_URL = os.getenv(
    "SUBMISSION_EVENT_FUNCTION_URL",
    "http://localhost:9001/2015-03-31/functions/function/invocations",
)


def create_initial_record(payload: dict) -> dict:
    response = requests.post(
        f"{DATA_SERVICE_URL}/submissions",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def fetch_submission(submission_id: str) -> dict:
    response = requests.get(
        f"{DATA_SERVICE_URL}/submissions/{submission_id}",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def run_background_pipeline(submission_id: str) -> None:
    submission = fetch_submission(submission_id)
    requests.post(
        SUBMISSION_EVENT_FUNCTION_URL,
        json={"submission": submission},
        timeout=10,
    )


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/api/submissions")
def create_submission():
    payload = request.get_json(force=True)
    submission = create_initial_record(payload)

    worker = threading.Thread(
        target=run_background_pipeline,
        args=(submission["id"],),
        daemon=True,
    )
    worker.start()

    return jsonify(submission), 201


@app.get("/api/submissions/<submission_id>")
def get_submission(submission_id: str):
    return jsonify(fetch_submission(submission_id))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
