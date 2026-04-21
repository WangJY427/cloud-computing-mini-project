from __future__ import annotations

import os

import requests
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__, template_folder="templates")

WORKFLOW_SERVICE_URL = os.getenv("WORKFLOW_SERVICE_URL", "http://localhost:5001")


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/submit")
def submit():
    payload = {
        "title": request.form.get("title", ""),
        "description": request.form.get("description", ""),
        "poster_filename": request.form.get("poster_filename", ""),
    }
    response = requests.post(
        f"{WORKFLOW_SERVICE_URL}/api/submissions",
        json=payload,
        timeout=10,
    )
    response.raise_for_status()
    submission_id = response.json()["id"]
    return redirect(url_for("submission_result", submission_id=submission_id))


@app.get("/submissions/<submission_id>")
def submission_result(submission_id: str):
    response = requests.get(
        f"{WORKFLOW_SERVICE_URL}/api/submissions/{submission_id}",
        timeout=10,
    )
    response.raise_for_status()
    submission = response.json()
    return render_template("result.html", submission=submission)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
