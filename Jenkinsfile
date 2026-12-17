pipeline {
    agent {
        label 'fa23-bse-058-linux'
    }

    options {
        skipDefaultCheckout(true)
    }

    triggers {
        pollSCM('* * * * *')
    }

    environment {
        REPORT_URL = 'http://host.docker.internal:5001/report'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.GIT_COMMIT_SHORT = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                }
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "======================================"
                    echo "Job Name     : ${JOB_NAME}"
                    echo "Build Number : ${BUILD_NUMBER}"
                    echo "Agent Name   : ${NODE_NAME}"
                    echo "Workspace    : ${WORKSPACE}"
                    echo "Git Commit   : ${GIT_COMMIT_SHORT}"
                    python3 --version
                    echo "======================================"
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                script {
                    catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                        sh '''
                            rm -f pytest-results.xml pytest-output.txt test-report.json
                            set +e
                            .venv/bin/python -m pytest -v --junitxml=pytest-results.xml > pytest-output.txt 2>&1
                            TEST_EXIT=$?
                            cat pytest-output.txt
                            exit $TEST_EXIT
                        '''
                    }
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''python3 - <<'EOF'
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

xml_path = "pytest-results.xml"
tests_list = []
total = 0
passed = 0
failed = 0
errors = 0
skipped = 0

if os.path.exists(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    for tc in root.iter("testcase"):
        total += 1
        name = tc.attrib.get("name", "unknown")
        classname = tc.attrib.get("classname", "")
        duration = float(tc.attrib.get("time", 0.0))
        failure_el = tc.find("failure")
        error_el = tc.find("error")
        skipped_el = tc.find("skipped")
        if failure_el is not None:
            failed += 1
            outcome = "FAILED"
            message = failure_el.attrib.get("message", "")
        elif error_el is not None:
            errors += 1
            outcome = "ERROR"
            message = error_el.attrib.get("message", "")
        elif skipped_el is not None:
            skipped += 1
            outcome = "SKIPPED"
            message = skipped_el.attrib.get("message", "")
        else:
            passed += 1
            outcome = "PASSED"
            message = ""
        tests_list.append({
            "name": name,
            "classname": classname,
            "status": outcome,
            "duration_seconds": duration,
            "message": message
        })
else:
    errors = 1

build_status = "FAILED" if (failed > 0 or errors > 0 or total == 0) else "PASSED"

report = {
    "registration_number": "fa23-bse-058",
    "job_name": os.environ.get("JOB_NAME", ""),
    "build_number": os.environ.get("BUILD_NUMBER", ""),
    "agent_name": os.environ.get("NODE_NAME", ""),
    "git_commit": os.environ.get("GIT_COMMIT_SHORT", ""),
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "status": build_status,
    "summary": {
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "skipped": skipped
    },
    "tests": tests_list
}

with open("test-report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("Generated test-report.json:")
print(json.dumps(report, indent=2))
EOF
'''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'test-report.json, pytest-results.xml, pytest-output.txt', allowEmptyArchive: true, fingerprint: true
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    echo "Sending report to ${REPORT_URL} ..."
                    curl -4 -sS -f --connect-timeout 10 --max-time 30 -X POST -H "Content-Type: application/json" --data-binary @test-report.json "${REPORT_URL}"
                    echo ""
                    echo "Report sent successfully."
                '''
            }
        }
    }
}