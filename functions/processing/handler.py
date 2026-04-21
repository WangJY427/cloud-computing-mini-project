from __future__ import annotations

import json
import os
from urllib import request


VALID_EXTENSIONS = ("jpg", "jpeg", "png")
RESULT_UPDATE_FUNCTION_URL = os.getenv(
    "RESULT_UPDATE_FUNCTION_URL",
    "http://localhost:9003/2015-03-31/functions/function/invocations",
)


def has_required_fields(payload: dict) -> bool:
    required_values = (
        payload.get("title", "").strip(),
        payload.get("description", "").strip(),
        payload.get("poster_filename", "").strip(),
    )
    return all(required_values)


def has_valid_filename(filename: str) -> bool:
    normalized = filename.strip().lower()
    return any(normalized.endswith(f".{extension}") for extension in VALID_EXTENSIONS)


def build_note(status: str) -> str:
    notes = {
        "INCOMPLETE": "One or more required fields are missing. Please complete the full submission.",
        "READY": "All checks passed. The poster submission is ready to share.",
    }
    return notes[status]


def build_revision_note(description: str, poster_filename: str) -> str:
    issues: list[str] = []
    if len(description.strip()) < 30:
        issues.append("Description must be at least 30 characters.")
    if not has_valid_filename(poster_filename):
        issues.append("Poster filename must end with .jpg, .jpeg, or .png.")
    return " ".join(issues)


def handle_processing_request(event: dict) -> dict:
    if not has_required_fields(event):
        status = "INCOMPLETE"
        note = build_note(status)
    elif len(event["description"].strip()) < 30 or not has_valid_filename(event["poster_filename"]):
        status = "NEEDS REVISION"
        note = build_revision_note(event["description"], event["poster_filename"])
    else:
        status = "READY"
        note = build_note(status)

    return {
        "submission_id": event["submission_id"],
        "status": status,
        "note": note,
    }


def lambda_handler(event: dict, _context: object) -> dict:
    result = handle_processing_request(event)
    http_request = request.Request(
        RESULT_UPDATE_FUNCTION_URL,
        data=json.dumps(result).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(http_request, timeout=10) as response:
        updated_submission = json.load(response)
    return {
        "message": "Processing completed and result update invoked.",
        "result": result,
        "updated_submission": updated_submission,
    }
