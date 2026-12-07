# ECEN 4273 Homework 5 - runs every step and pauses at each screenshot.
# Usage: start Docker Desktop, open PowerShell in the folder with this file, then run:
#   powershell -ExecutionPolicy Bypass -File .\run_hw5.ps1

$ErrorActionPreference = 'Continue'   # native stderr warnings shouldn't abort; Run() checks exit codes
$utf8 = New-Object System.Text.UTF8Encoding($false)   # no BOM, so kubectl parses cleanly
$here = (Get-Location).Path

function Pause-For($msg) {
    Write-Host ""
    Write-Host ">>> $msg" -ForegroundColor Yellow
    Read-Host ">>> Press Enter when done" | Out-Null
    Write-Host ""
}
function Header($msg) { Write-Host "`n================ $msg ================" -ForegroundColor Cyan }
function Run($cmd) {
    Write-Host "PS> $cmd" -ForegroundColor Green
    Invoke-Expression $cmd
    if ($LASTEXITCODE -ne 0) { throw "Command failed: $cmd" }
}
function Write-NoBom($name, $text) { [IO.File]::WriteAllText((Join-Path $here $name), $text, $utf8) }

function Wait-ForThree {
    for ($i = 0; $i -lt 90; $i++) {
        $lines = @(kubectl get pods -l app=web --no-headers 2>$null | Where-Object { $_.Trim() })
        $ready = @($lines | Where-Object { $p = $_ -split '\s+'; $p[1] -eq '1/1' -and $p[2] -eq 'Running' })
        if ($lines.Count -eq 3 -and $ready.Count -eq 3) { return }
        Start-Sleep -Seconds 2
    }
    throw "Timed out waiting for 3 running Pods."
}

# ---- prerequisites ----
foreach ($t in 'docker', 'minikube', 'kubectl') {
    if (-not (Get-Command $t -ErrorAction SilentlyContinue)) { throw "Missing: $t - install it first." }
}
docker info *> $null
if ($LASTEXITCODE -ne 0) { throw "Docker isn't running. Start Docker Desktop and rerun." }

# ---- manifests (replicas starts at 1) ----
$deployment = @"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
spec:
  replicas: 1
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    spec:
      containers:
        - name: nginx
          image: nginx:stable
          ports:
            - containerPort: 80
"@
$service = @"
apiVersion: v1
kind: Service
metadata:
  name: web-service
spec:
  type: ClusterIP
  selector:
    app: web
  ports:
    - protocol: TCP
      port: 80
      targetPort: 80
"@
Write-NoBom 'deployment.yaml' ($deployment -replace "`r`n", "`n")
Write-NoBom 'service.yaml'    ($service    -replace "`r`n", "`n")

$pf = $null
try {
    # ---- (1) start Kubernetes ----
    Header "STEP 1: start Minikube"
    Run "minikube start --driver=docker"
    Run "kubectl get nodes"

    # ---- (2) deploy + access ----
    Header "STEP 2: deploy"
    Run "kubectl apply -f deployment.yaml"
    Run "kubectl apply -f service.yaml"
    Run "kubectl rollout status deployment/web"
    Clear-Host
    Run "kubectl get 'deployments,pods,services'"
    Pause-For "SCREENSHOT A: screenshot this window now (Win+Shift+S). Shows the Deployment + 1 Pod."

    $port = 8080
    if (Get-NetTCPConnection -LocalPort 8080 -State Listen -ErrorAction SilentlyContinue) { $port = 8081 }
    $pf = Start-Process kubectl -ArgumentList "port-forward", "service/web-service", "$($port):80" `
          -WindowStyle Hidden -PassThru
    Start-Sleep -Seconds 4
    $url = "http://localhost:$port"
    Start-Process $url
    Pause-For "SCREENSHOT B: screenshot the 'Welcome to nginx!' page in your browser ($url)."

    # ---- (3) scale to 3 ----
    Header "STEP 3: scale to 3"
    $text = [IO.File]::ReadAllText((Join-Path $here 'deployment.yaml')) -replace 'replicas: 1', 'replicas: 3'
    Write-NoBom 'deployment.yaml' $text
    Run "kubectl apply -f deployment.yaml"
    Wait-ForThree
    Clear-Host
    Run "kubectl get pods -l app=web"
    Pause-For "SCREENSHOT C: screenshot this window (three Running Pods)."

    # ---- (4) self-healing ----
    Header "STEP 4: delete a Pod"
    $before = @((kubectl get pods -l app=web -o jsonpath='{.items[*].metadata.name}') -split '\s+' | Where-Object { $_ })
    $victim = $before[0]
    Clear-Host
    Run "kubectl delete pod $victim"
    Wait-ForThree
    $after = @((kubectl get pods -l app=web -o jsonpath='{.items[*].metadata.name}') -split '\s+' | Where-Object { $_ })
    $new = @($after | Where-Object { $before -notcontains $_ })[0]
    Run "kubectl get pods -l app=web"
    Write-Host ""
    Write-Host "Deleted Pod:     $victim"
    Write-Host "Replacement Pod: $new"
    Write-NoBom 'pod_names.txt' "Deleted Pod: $victim`nReplacement Pod: $new`n"
    Pause-For "SCREENSHOT D: screenshot this window (3 Pods + deleted/replacement names)."

    Header "DONE"
    Write-Host "Files for Canvas: deployment.yaml (now replicas: 3) and service.yaml"
    Write-Host "Pod names saved to pod_names.txt"
    Write-Host "Send the 4 screenshots + pod_names.txt back to Claude to build the PDF."
}
finally {
    if ($pf -and -not $pf.HasExited) { Stop-Process -Id $pf.Id -Force }
}
