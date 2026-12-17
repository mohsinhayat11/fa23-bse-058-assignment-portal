import json
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
OUTPUT = Path(__file__).parent / "received-report.json"


@app.post("/report")
def report():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify(success=False, message="JSON expected"), 400
    OUTPUT.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print("Report received:", json.dumps(data, indent=2), flush=True)
    return jsonify(success=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
