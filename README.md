# Docker Image Security Scanner

![Security Scan](https://github.com/YOUR_USERNAME/docker-image-security-scanner/actions/workflows/security-scan.yml/badge.svg)

A **DevSecOps CI/CD pipeline** that automatically scans every Docker image for vulnerabilities,
misconfigurations, and leaked secrets — blocking unsafe images before they reach production.

---

## What this project does

Every time you push code, a 5-job security pipeline runs automatically:

```
git push
    │
    ▼
Job 1: Build Docker image
    │
    ├──▶ Job 2: Trivy scan (CVE database — OS + library vulnerabilities)
    │         └── BLOCKS pipeline if CRITICAL CVEs found
    │
    ├──▶ Job 3: Hadolint (Dockerfile best-practices lint)
    │         └── BLOCKS on ERROR-level violations
    │
    ├──▶ Job 4: Gitleaks (secret detection across all git history)
    │         └── BLOCKS if API keys / passwords / tokens found
    │
    └──▶ Job 5: Security Gate
              └── All 3 must pass — or pipeline fails
```

---

## Tools used

| Tool | What it scans | Why it matters |
|------|--------------|----------------|
| **Trivy** | OS packages + Python libs — compares against CVE databases (NVD, GitHub Advisory) | Finds real exploitable vulnerabilities in your image |
| **Hadolint** | Dockerfile syntax and best practices | Catches: running as root, missing --no-cache-dir, unpinned FROM, apt-get upgrade |
| **Gitleaks** | All git commits — 100+ secret patterns | Prevents accidentally committed API keys, passwords, tokens from reaching GitHub |

---

## Architecture

```
Developer Laptop
│
│  git push
│
▼
GitHub Repository
│
▼
GitHub Actions Runner (Ubuntu)
│
├── docker build → image.tar (artifact)
│
├── trivy scan image.tar
│   ├── ALL severities → table output (informational)
│   ├── CRITICAL only  → exit-code 1 (pipeline gate)
│   └── JSON report    → uploaded as artifact (30-day retention)
│
├── hadolint Dockerfile
│   └── ERROR level → exit-code 1
│
├── gitleaks --full-history
│   └── any secret found → exit-code 1
│
└── security-gate job
    └── all must be "success" → green pipeline
```

---

## Pipeline output example

When the pipeline runs you see this in GitHub Actions → Summary tab:

```
## Trivy Security Scan Results

| Severity | Count |
|----------|-------|
| CRITICAL | 0     |
| HIGH     | 2     |
| MEDIUM   | 5     |
| LOW      | 12    |
| UNKNOWN  | 1     |

Image scanned: user-api:a3f9c21b...
Scan time: Mon May 25 08:32:14 UTC 2026
```

---

## How to run Trivy locally (Windows PowerShell)

```powershell
# Install Trivy on Windows
winget install aquasecurity.trivy

# Build your image first
docker build -t user-api:local .

# Run full scan
trivy image user-api:local

# Run with config file
trivy image --config trivy.yaml user-api:local

# Scan only CRITICAL (same as pipeline gate)
trivy image --severity CRITICAL --exit-code 1 user-api:local
```

---

## How to run Gitleaks locally

```powershell
# Install
winget install zricethezav.gitleaks

# Scan current repo
gitleaks detect --source . -v

# Scan git history (same as pipeline)
gitleaks detect --source . --log-opts="HEAD" -v
```

---

## Understanding Trivy severity levels

| Severity | What it means | Action |
|----------|--------------|--------|
| CRITICAL | Known exploit, likely weaponised | Block immediately, fix now |
| HIGH     | Serious vulnerability, exploit possible | Fix within 24 hours |
| MEDIUM   | Moderate risk, may need specific conditions | Fix within sprint |
| LOW      | Minimal risk, theoretical | Track, fix eventually |
| UNKNOWN  | Not yet scored by NVD | Review manually |

---

## Understanding Hadolint rules

The most important rules this catches:

```dockerfile
# DL3006 — WARN: Always tag the version of the image you use
FROM python:latest        # BAD  — latest changes unpredictably
FROM python:3.11-slim     # GOOD — pinned version

# DL3042 — WARN: Avoid use of cache directory with pip
RUN pip install flask               # BAD  — cache stored in image layer
RUN pip install --no-cache-dir flask # GOOD — smaller image

# DL3045 — WARN: `COPY` to a relative destination
COPY app.py /                # BAD  — copies to root
COPY app.py .               # GOOD — copies to WORKDIR

# SC2039 — ERROR: non-standard bash feature
RUN source /etc/profile     # BAD  — source not in sh
RUN . /etc/profile          # GOOD — POSIX-compliant
```

---

## What I learned building this

- **Shift-left security**: catching CVEs at build time costs 1 minute. Catching them in production costs days of incident response
- **Trivy exit codes**: `exit-code: 0` = report only (informational). `exit-code: 1` = block pipeline on findings
- **Gitleaks full history scan**: `fetch-depth: 0` is required — without it, GitHub Actions only fetches the latest commit and misses historical secret leaks
- **continue-on-error + manual fail**: used to capture the scan result, still show output, then fail explicitly with a clear message
- **GitHub Actions Job Summary**: `>> $GITHUB_STEP_SUMMARY` writes to the pipeline summary page — cleaner than reading raw logs

---

## Tech stack

`Docker` · `GitHub Actions` · `Trivy` · `Hadolint` · `Gitleaks` · `Python Flask` · `DevSecOps`

---

## Project series

This is part of a 90-day DevOps/SRE/DevSecOps/Platform Engineering project series.

| # | Project | Skills |
|---|---------|--------|
| 1 | [SRE Auto-Scaling Observability Platform](https://github.com/YOUR_USERNAME/sre-autoscaling-observability) | GKE, Terraform, Prometheus, Grafana, HPA |
| 2 | Docker Image Security Scanner (this repo) | DevSecOps, Trivy, Gitleaks, Hadolint, GitHub Actions |
