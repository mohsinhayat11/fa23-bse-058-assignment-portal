# Assignment Submission Portal — Jenkins CI (FA23-BSE-058)

## Overview
Flask-based Assignment Submission Portal integrated with a Dockerized Jenkins Controller–Agent CI pipeline (`fa23-bse-058`).

- **GitHub Repository:** https://github.com/mohsinhayat11/fa23-bse-058-assignment-portal.git
- **Jenkins UI:** http://localhost:8081 (host port `8081` mapped to container port `8080`)
- **Report Receiver:** http://localhost:5001 (listens on `0.0.0.0:5001`)

## Resource Naming Convention
| Component | Name |
| --- | --- |
| Docker Network | `fa23-bse-058-jenkins-network` |
| Controller Container | `fa23-bse-058-jenkins-controller` |
| Agent Container | `fa23-bse-058-jenkins-agent` |
| Agent Node / Label | `fa23-bse-058-linux` |
| Pipeline Job | `fa23-bse-058-assignment-pipeline` |
| Controller Volume | `fa23-bse-058-jenkins-home` |
| Agent Workspace Volume | `fa23-bse-058-agent-workspace` |

## 1. Run the App & Tests Locally
```powershell
python -m pip install -r requirements.txt
python app.py          # [http://127.0.0.1:3000](http://127.0.0.1:3000)
python -m pytest -v    # Run automated tests
```

## 2. Start the Local Report Receiver (Outside Docker)
Keep this running in a separate terminal before triggering builds:
```powershell
python receiver.py     # Saves incoming JSON to received-report.json on port 5001
```

## 3. Docker Network, Volumes & Jenkins Controller
```powershell
docker network create fa23-bse-058-jenkins-network
docker volume create fa23-bse-058-jenkins-home
docker volume create fa23-bse-058-agent-workspace

docker run -d `
  --name fa23-bse-058-jenkins-controller `
  --network fa23-bse-058-jenkins-network `
  -p 8081:8080 -p 50000:50000 `
  -v fa23-bse-058-jenkins-home:/var/jenkins_home `
  --cpus="2" --memory="2g" `
  --restart unless-stopped `
  jenkins/jenkins:lts
```
Unlock Jenkins with `docker exec fa23-bse-058-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword`, install suggested plugins, then set **Built-In Node** executors to `0`.

## 4. Build & Run the Jenkins Agent
Create a permanent agent node named `fa23-bse-058-linux` (label `fa23-bse-058-linux`, 1 executor, remote root `/home/jenkins/agent`, connect via WebSocket to controller), then build and start the agent container:
```powershell
docker build -f Dockerfile.agent -t fa23-bse-058-jenkins-agent-image .

docker run -d `
  --name fa23-bse-058-jenkins-agent `
  --network fa23-bse-058-jenkins-network `
  --add-host=host.docker.internal:host-gateway `
  -v fa23-bse-058-agent-workspace:/home/jenkins/agent `
  --cpus="1.5" --memory="1g" `
  --restart unless-stopped `
  -e JENKINS_URL=http://fa23-bse-058-jenkins-controller:8080 `
  -e JENKINS_SECRET=<YOUR_AGENT_SECRET> `
  -e JENKINS_AGENT_NAME=fa23-bse-058-linux `
  -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent `
  -e JENKINS_WEB_SOCKET=true `
  fa23-bse-058-jenkins-agent-image
```

## 5. Jenkins Pipeline Configuration
Create a Pipeline job named `fa23-bse-058-assignment-pipeline`:
- **Trigger:** Poll SCM (`* * * * *`)
- **Definition:** Pipeline script from SCM (Git)
- **Repository URL:** `https://github.com/mohsinhayat11/fa23-bse-058-assignment-portal.git`
- **Branch Specifier:** `*/main`
- **Script Path:** `Jenkinsfile`

Stages executed on `fa23-bse-058-linux`: Checkout, Environment Check, Install Dependencies, Test, Generate Report, Archive Artifacts, and Send Report (`http://host.docker.internal:5001/report`). Even when tests fail, the build is marked `FAILED` while reports are still generated, archived, and sent.