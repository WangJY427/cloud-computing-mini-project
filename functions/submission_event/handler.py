from __future__ import annotations

import json
import os
from urllib import request


PROCESSING_FUNCTION_URL = os.getenv(
    "PROCESSING_FUNCTION_URL",
    "http://localhost:9002/2015-03-31/functions/function/invocations",
)


def handle_submission_event(event: dict) -> dict:
    submission = event["submission"]
    return {
        "submission_id": submission["id"],
        "title": submission.get("title", ""),
        "description": submission.get("description", ""),
        "poster_filename": submission.get("poster_filename", ""),
    }


def lambda_handler(event: dict, _context: object) -> dict:
    processing_request = handle_submission_event(event)
    http_request = request.Request(
        PROCESSING_FUNCTION_URL,
        data=json.dumps(processing_request).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(http_request, timeout=10) as response:
        processing_result = json.load(response)
    return {
        "message": "Submission event forwarded to processing function.",
        "processing_result": processing_result,
    }
