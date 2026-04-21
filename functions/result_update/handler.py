from __future__ import annotations

import json
import os
from urllib import request


DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://localhost:5002")


def handle_result_update(event: dict, data_service_url: str | None = None) -> dict:
    resolved_data_service_url = data_service_url or DATA_SERVICE_URL
    submission_id = event["submission_id"]
    status = event["status"]
    note = event["note"]
    http_request = request.Request(
        f"{resolved_data_service_url}/submissions/{submission_id}",
        data=json.dumps(
            {
                "status": status,
                "note": note,
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="PATCH",
    )
    with request.urlopen(http_request, timeout=10) as response:
        return json.load(response)


def lambda_handler(event: dict, _context: object) -> dict:
    return handle_result_update(event)
