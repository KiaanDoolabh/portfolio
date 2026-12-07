# Kubernetes Deployment on Minikube (ECEN 4273, HW 5)

This homework deploys an nginx web server on a local Kubernetes cluster and shows how a Deployment keeps itself running.

- `deployment.yaml` – Deployment `web` running the `nginx:stable` image, scaled from 1 replica to 3.
- `service.yaml` – ClusterIP Service `web-service` that sends port 80 to the Pods.
- `run_hw5.ps1` – PowerShell script that does the whole exercise step by step:
  1. checks Docker, Minikube and kubectl
  2. starts the cluster and applies the manifests
  3. opens the service in a browser
  4. scales to three replicas
  5. deletes a Pod and confirms the Deployment replaces it on its own (see `pod_names.txt`)

```powershell
# Start Docker Desktop first
powershell -ExecutionPolicy Bypass -File .\run_hw5.ps1
```
