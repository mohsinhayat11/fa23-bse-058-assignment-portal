from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__)
BASE = Path(__file__).parent
submissions = []


def is_valid_url(value):
    try:
        parsed = urlparse(value)
    except (ValueError, TypeError, AttributeError):
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


@app.get("/")
def home():
    return send_from_directory(BASE, "index.html")


@app.get("/api/submissions")
def list_submissions():
    return jsonify(success=True, data=submissions)


@app.post("/api/submissions")
def submit():
    data = request.get_json(silent=True) or request.form
    fields = ("name", "regNo", "title", "submissionUrl")
    if not all(data.get(f) for f in fields):
        return jsonify(success=False, message="Validation Error: All fields (name, regNo, title, submissionUrl) are required."), 400
    if not is_valid_url(data["submissionUrl"]):
        return jsonify(success=False, message="Validation Error: Invalid submission URL provided."), 400
    item = {"id": len(submissions) + 1, **{f: data[f] for f in fields},
            "submittedAt": datetime.now(timezone.utc).isoformat()}
    submissions.append(item)
    return jsonify(success=True, message="Submission saved successfully!", data=item), 201


if __name__ == "__main__":
    app.run(port=3000)
