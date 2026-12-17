# Assignment Submission Portal (CSC418)

Flask version of the Midterm portal. Registration: fa23-bse-058

## Setup
    python -m pip install -r requirements.txt

## Run the portal
    python app.py
Open http://localhost:3000

## Run tests
    python -m pytest -v

## Run the local report receiver
    python receiver.py
Listens on 0.0.0.0:5001, POST /report, saves received-report.json.
