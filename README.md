# Self-Healing Campus Notice Board

A lightweight, high-availability **Campus Notice Board** DevOps project built with **Python Flask**, **Docker**, **Kubernetes**, **Jenkins**, and **Slack**.

## Project Structure

```text
campus-notice-board/
├── app.py               # Single-file Flask app with UI & /health probe
├── requirements.txt     # Python dependencies (Flask)
├── Dockerfile           # Container image (python:3.11-slim)
├── Jenkinsfile          # Declarative CI/CD pipeline with Slack alerts
├── k8s/
│   ├── deployment.yml   # 3-replica Deployment with livenessProbe on /health
│   └── service.yml      # NodePort Service (80 -> 5000 -> 30089)
└── README.md            # Verification & Demo Guide
```

---

## 1. Local Verification

### Run with Python
```powershell
pip install -r requirements.txt
python app.py
```
Visit `http://localhost:5000` and `http://localhost:5000/health`.

### Build & Test with Docker
```powershell
docker build -t campus-notice-board:latest .
docker run --rm -p 5000:5000 campus-notice-board:latest
```

---

## 2. Deploy to Local Kubernetes (Docker Desktop)

Ensure **Docker Desktop -> Settings -> Kubernetes -> Enable Kubernetes** is checked.

```powershell
kubectl apply -f k8s/deployment.yml
kubectl apply -f k8s/service.yml
kubectl get pods -l app=notice-board
```

### Access the Notice Board
Open in your browser or test via `curl`:
```text
http://localhost:30089
```
```powershell
curl http://localhost:30089/health
```
Refresh `http://localhost:30089` multiple times to see the **`Served by Pod: <hostname>`** badge switch across the 3 running pods, demonstrating Kubernetes load balancing.

---

## 3. Demonstrate Kubernetes Self-Healing

1. List the 3 running pods:
   ```powershell
   kubectl get pods -l app=notice-board
   ```
2. Delete one pod manually (replace `<pod-name>` with a name from step 1):
   ```powershell
   kubectl delete pod <pod-name>
   ```
3. Immediately watch Kubernetes automatically spin up a replacement pod to maintain `replicas: 3`:
   ```powershell
   kubectl get pods -l app=notice-board -w
   ```
   Meanwhile, `http://localhost:30089` continues serving traffic without downtime.

---

## 4. CI/CD Pipeline Setup (GitHub + Pinggy + Jenkins + Slack)

### A. Push Project to GitHub
```powershell
git init
git add .
git commit -m "Initial commit: Self-Healing Campus Notice Board"
git branch -M main
git remote add origin https://github.com/<your-username>/campus-notice-board.git
git push -u origin main
```

### B. Expose Local Jenkins with Pinggy (`pinggy.io` -> `/github-webhook/`)
Assuming Jenkins is running locally on port `8080`:
```powershell
ssh -p 443 -R0:localhost:8080 a.pinggy.io
```
Copy the HTTPS URL printed by Pinggy (e.g., `https://rnxyz-123-45-67-89.a.free.pinggy.link`), then in your GitHub repository:
1. Go to **Settings -> Webhooks -> Add webhook**.
2. Set **Payload URL** to:
   ```text
   https://<your-pinggy-domain>/github-webhook/
   ```
3. Set **Content type** to `application/json`.
4. Select **Just the `push` event** and click **Add webhook**.

### C. Jenkins & Slack Configuration
1. Install the **Slack Notification** plugin in Jenkins and configure your Slack workspace token under **Manage Jenkins -> System -> Slack**, targeting channel `#devops-alerts`.
2. Create a **Pipeline** job in Jenkins:
   - Under **Build Triggers**, enable **GitHub hook trigger for GITScm polling**.
   - Under **Pipeline**, set **Definition** to **Pipeline script from SCM** -> **Git**, enter your repository URL, branch `*/main`, and script path `Jenkinsfile`.
3. Push any change (for example, update `APP_VERSION` or a notice in `app.py`) to trigger an automated build, Kubernetes rollout restart, and `#devops-alerts` Slack notification:
   ```powershell
   git add app.py
   git commit -m "Update campus notice board"
   git push origin main
   ```
