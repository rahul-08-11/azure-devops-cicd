# 🚀 Production-Grade CI/CD on Azure — Build, Test, Deploy, Zero Downtime

A production-grade CI/CD pipeline that automatically builds, tests, and deploys a containerized Python web application to Azure App Service — with **zero downtime deployments** using deployment slot swapping and **no credentials stored anywhere** thanks to Azure Managed Identity.

---

## Table of Contents

- [Demo](#-demo)
- [What Is This?](#-what-is-this)
- [Purpose](#-purpose)
- [What This Achieves](#-what-this-achieves)
- [Architecture](#-architecture)
- [How the Deployment Flow Works](#-how-the-deployment-flow-works)
- [Branch Strategy](#-branch-strategy)
- [Security — Managed Identity](#-security--managed-identity)
- [Prerequisites](#-prerequisites)
- [Self-Hosted Agent Setup](#-self-hosted-agent-setup)
- [Infrastructure Setup](#-infrastructure-setup)
- [Azure DevOps Service Connections](#-azure-devops-service-connections)
- [Pipeline Configuration](#-pipeline-configuration)
- [Repository Structure](#-repository-structure)
- [License](#-license)

---

## 📹 Demo

> A short video below demonstrates the slot swap in action. Continuous requests are made to the production URL and the response updates instantly to reflect the new deployment — **with no errors, no interruptions, and no downtime**.

<video src="https://github.com/user-attachments/assets/87dec888-95f3-4814-874b-c449b35ea9c6" controls width="100%"></video>

![azuredevops](https://github.com/user-attachments/assets/e81b9779-cc56-479b-a77c-6f869322b9e3)
---

## 📌 What Is This?

This project implements a fully automated CI/CD pipeline for a Python web application running inside a Docker container. The pipeline handles everything from running tests to deploying to production — without any manual steps and without dropping a single request from clients.

The pipeline uses:

- **Azure DevOps Pipelines** to orchestrate build, test, and deploy stages
- **Azure Container Registry (ACR)** to store Docker images securely
- **Azure App Service** to host the containerized application
- **Deployment Slots** to achieve zero downtime releases
- **Managed Identity** to securely authenticate between Azure services — no passwords or secrets stored anywhere
- **Self-Hosted Agent** to run pipeline jobs on your own machine for free

---

## 🎯 Purpose

The goal of this setup is to solve a real-world problem: how do you ship code to production quickly and safely, without ever taking your application offline?

Traditional deployments restart the app, causing downtime. This pipeline eliminates that by deploying new code to a staging environment first, validating it, and then doing an instant slot swap that routes all traffic to the new version atomically.

---

## ✅ What This Achieves

- **Zero downtime deployments** — production traffic is never interrupted during a release
- **Automated testing** — every push to every branch runs the test suite before anything is deployed
- **Secure by design** — Managed Identity is used throughout, meaning no credentials are ever stored in environment variables or pipeline secrets
- **Staging environment** — every change is deployed and validated in staging before it ever reaches production
- **Instant rollback** — if something goes wrong in production, the slot swap can be reversed in seconds
- **Clean branch strategy** — `dev` deploys to staging, merging to `main` promotes to production
- **Free to run** — uses a self-hosted agent on your local machine, no Microsoft-hosted agent minutes required

---

## 🏗️ Architecture

```
Developer
    │
    │  push
    ▼
GitHub (dev branch)
    │
    ▼
Azure DevOps Pipeline (Self-Hosted Agent)
    │
    ├── Stage 1: Run Tests (pytest)
    │
    ├── Stage 2: Build Docker Image
    │               │
    │               └── Push to ACR
    │
    └── Stage 3: Deploy to Staging Slot
                    │
                    ▼
            Staging Slot
            <your-app>-staging.azurewebsites.net
                    │
                    │  PR: dev → main (reviewed & merged)
                    ▼
Azure DevOps Pipeline (Self-Hosted Agent)
    │
    ├── Stage 1: Run Tests (pytest)
    │
    └── Stage 2: Swap Staging ⇄ Production
                    │
                    ▼
            Production Slot ✅
            <your-app>.azurewebsites.net
```

---

## 🔄 How the Deployment Flow Works

1. Developer pushes code to the `dev` branch
2. Pipeline automatically triggers and runs all tests
3. If tests pass, a Docker image is built and pushed to ACR with a unique build tag
4. The image is deployed to the **staging slot**
5. The team tests and validates the staging URL
6. Developer opens a Pull Request from `dev` → `main`
7. Pipeline runs tests again on the PR — no deployment happens yet
8. PR is reviewed, approved and merged into `main`
9. Pipeline triggers on `main`, runs tests one final time
10. Azure performs an **instant slot swap** — staging becomes production with zero downtime
11. Production is live with the new version, old version moves to staging for instant rollback if needed

---

## 🌿 Branch Strategy

| Branch | What Happens | Deployed To |
|---|---|---|
| `dev` | Tests run → Image built → Deployed | Staging slot |
| `main` | Tests run → Slot swap | Production slot |
| Any PR | Tests run only | Nowhere (validation only) |

> **Tip:** Only README, markdown, and documentation file changes do not trigger the pipeline. See [Pipeline Configuration](#-pipeline-configuration) for path exclusion details.

---

## 🔐 Security — Managed Identity

No passwords. No secrets. No admin credentials stored anywhere.

Azure Managed Identity is used to authenticate the Web App directly with ACR. This means:

- The web app has its own Azure identity
- That identity is granted `AcrPull` permission on the registry
- Azure handles token exchange automatically behind the scenes
- Nothing sensitive is ever stored in app settings or pipeline variables

This applies to both the **production slot** and the **staging slot** — each has its own managed identity with its own role assignment.

---

## 🧰 Prerequisites

Before you begin, make sure you have the following:

- [ ] [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) installed and logged in (`az login`)
- [ ] [Docker](https://docs.docker.com/get-docker/) installed on your local machine
- [ ] [Python 3](https://www.python.org/downloads/) installed on your local machine
- [ ] An [Azure account](https://azure.microsoft.com/en-us/free/) (free tier works)
- [ ] An [Azure DevOps](https://dev.azure.com/) organization and project created
- [ ] A GitHub repository connected to Azure DevOps

---

## 🤖 Self-Hosted Agent Setup

> Since Azure DevOps free tier has limited pipeline minutes for Microsoft-hosted agents, this project uses a **self-hosted agent running on your local machine**. This gives you unlimited pipeline minutes at no cost.

### Step 1 — Create an Agent Pool in Azure DevOps

1. Go to **Azure DevOps → Project Settings → Agent Pools**
2. Click **Add pool**
3. Pool type: **Self-hosted**
4. Name it (e.g. `selfhostedpool`)
5. Click **Create**

### Step 2 — Download and Configure the Agent

1. Inside your new pool, click **New agent**
2. Select **Linux → x64**
3. Follow the steps shown:

```bash
# Create a directory for the agent
mkdir myagent && cd myagent

# Extract the downloaded agent package
tar zxvf ~/Downloads/vsts-agent-linux-x64-<version>.tar.gz

# Configure the agent
./config.sh
```

During `./config.sh` you will be prompted for:

| Prompt | Value |
|---|---|
| Server URL | `https://dev.azure.com/<your-org>` |
| Authentication type | `PAT` |
| Personal Access Token | Generate one from Azure DevOps → User Settings → Personal Access Tokens (scope: Agent Pools - Read & Manage) |
| Agent pool | Name of your pool e.g. `selfhostedpool` |
| Agent name | Any name e.g. `my-local-agent` |

### Step 3 — Run the Agent

**Run interactively** (good for testing):

```bash
./run.sh
```

**Run as a service** (recommended — starts automatically on boot):

```bash
sudo ./svc.sh install
sudo ./svc.sh start
```

### Step 4 — Verify Agent is Online

Go to **Azure DevOps → Project Settings → Agent Pools → your pool → Agents** and confirm your agent shows as **Online** (green).

### Step 5 — Update Pipeline to Use Your Pool

In your `azure-pipelines.yml`, make sure all jobs reference your pool name:

```yaml
pool:
  name: 'selfhostedpool'
```

> **Note:** Keep the agent running whenever you expect the pipeline to trigger. If the agent is offline, pipeline jobs will queue and wait until it comes back online.

---

## 🛠️ Infrastructure Setup

> Replace `<placeholders>` with your own values throughout.

| Placeholder | Description |
|---|---|
| `<resource-group>` | Your Azure resource group name |
| `<acr-name>` | Your Azure Container Registry name (globally unique) |
| `<plan-name>` | Your App Service Plan name |
| `<app-name>` | Your Web App name (globally unique) |
| `<location>` | Azure region e.g. `eastus2` |

---

### 1. Create Resource Group

```bash
az group create \
  --name <resource-group> \
  --location <location>
```

### 2. Create Azure Container Registry

```bash
az acr create \
  --name <acr-name> \
  --resource-group <resource-group> \
  --sku Basic \
  --location <location>
```

### 3. Create App Service Plan and Web App

```bash
az appservice plan create \
  --name <plan-name> \
  --resource-group <resource-group> \
  --is-linux \
  --sku P1V3 \
  --location <location> \
&& \
az webapp create \
  --name <app-name> \
  --resource-group <resource-group> \
  --plan <plan-name> \
  --deployment-container-image-name nginx
```

> `nginx` is used as a placeholder image. The pipeline will override it on first deploy.

### 4. Enable System Assigned Managed Identity

Go to **Azure Portal → Web App → Identity → System Assigned** → Toggle **On** → **Save**.

### 5. Assign AcrPull Role to Web App

Go to **Azure Portal → ACR → Access Control (IAM) → Add Role Assignment**:
- Role: `AcrPull`
- Assign access to: `Managed Identity`
- Select your web app

### 6. Enable Managed Identity for ACR Pulls

```bash
# Verify current setting
az webapp config show \
  --name <app-name> \
  --resource-group <resource-group> \
  --query acrUseManagedIdentityCreds

# If false, enable it
az webapp config set \
  --name <app-name> \
  --resource-group <resource-group> \
  --generic-configurations '{"acrUseManagedIdentityCreds": true}'
```

### 7. Set Production Environment Variables

```bash
az webapp config appsettings set \
  --name <app-name> \
  --resource-group <resource-group> \
  --settings ENVIRONMENT="Production" WEBSITES_PORT=8000
```

### 8. Create Staging Slot

```bash
az webapp deployment slot create \
  --name <app-name> \
  --resource-group <resource-group> \
  --slot staging
```

### 9. Enable Managed Identity on Staging Slot

```bash
# Enable managed identity
az webapp identity assign \
  --name <app-name> \
  --resource-group <resource-group> \
  --slot staging

# Get staging slot principal ID
SLOT_PRINCIPAL_ID=$(az webapp identity show \
  --name <app-name> \
  --resource-group <resource-group> \
  --slot staging \
  --query principalId -o tsv)

# Get ACR resource ID
ACR_ID=$(az acr show \
  --name <acr-name> \
  --query id -o tsv)

# Assign AcrPull role
az role assignment create \
  --assignee $SLOT_PRINCIPAL_ID \
  --role AcrPull \
  --scope $ACR_ID

# Enable managed identity for ACR pulls
az webapp config set \
  --name <app-name> \
  --resource-group <resource-group> \
  --slot staging \
  --generic-configurations '{"acrUseManagedIdentityCreds": true}'
```

### 10. Set Staging Environment Variables

```bash
az webapp config appsettings set \
  --name <app-name> \
  --resource-group <resource-group> \
  --slot staging \
  --settings ENVIRONMENT="Staging" WEBSITES_PORT=8000
```

---

## 🔗 Azure DevOps Service Connections

Create these in **Azure DevOps → Project Settings → Service Connections**:

| Name | Type | Purpose |
|---|---|---|
| `acr_connection_1` | Docker Registry | Push images to ACR |
| `azure_connection` | Azure Resource Manager | Deploy to App Service |

---

## ⚙️ Pipeline Configuration

The pipeline is defined in `azure-pipelines.yml` at the root of the repository.

### Path Exclusions

Certain file changes do not trigger the pipeline to avoid unnecessary builds:

```yaml
trigger:
  branches:
    include:
      - dev
      - main
  paths:
    exclude:
      - README.md
      - docs/**
      - '*.md'
      - .gitignore
```

### Pipeline Stages Overview

| Stage | Runs On | Condition |
|---|---|---|
| Test | `dev` and `main` | Always |
| Build & Push Image | `dev` only | Tests passed |
| Deploy to Staging | `dev` only | Build passed |
| Swap to Production | `main` only | Tests passed |

---

## 📁 Repository Structure

```
├── app/                  # Python application code
├── tests/                # pytest test files
├── Dockerfile            # Container definition
└── azure-pipelines.yml   # CI/CD pipeline definition
```

---

Thank you for reading! Please don't forget to [star](https://github.com/rahul-08-11/azure-devops-cicd/)!