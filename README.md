# 💰 AWS Cost Governance & FinOps Automation Platform

![AWS](https://img.shields.io/badge/AWS-%23FF9900.svg?style=for-the-badge&logo=amazon-aws&logoColor=white)
![Terraform](https://img.shields.io/badge/terraform-%23623CE4.svg?style=for-the-badge&logo=terraform&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

---
## Architecture Diagram
![FinOps Architecture](./architecture/Architecture%20Diagram.jpg)
## 📺 Video Walkthrough

✨ **[Click here to watch the full project walkthrough on YouTube](https://www.youtube.com/watch?v=xaZf9MC0LNm3bmZi)** ✨

---

This is a serverless, automatic cost control system built 
to stop cloud waste. It acts like an automated cloud accountant. 
The system checks your AWS accounts for untagged or unmapped 
resources, calculates your daily bills, and sends email alerts. 

Most importantly, it has a built-in safety switch. It will never 
delete or stop anything without an admin manually approving the action 
first. It is fully built using Terraform (Infrastructure as Code) 
and runs 100% inside the AWS Free Tier, costing $0 to operate.

---

## 🏗️ How the System Flows

*Here is the exact step-by-step path the data takes through the cloud:*

![FinOps Architecture](./architecture/Architecture%20Diagram.png)

1. **The Timer:** Amazon EventBridge triggers the system once every day.
2. **The Scanner:** An AWS Lambda function boots up, reads your total spend 
   using the Cost Explorer API, and scans your environments (`dev`, `staging`, `prod`) 
   to check if any EC2 instances are missing proper tags.
3. **The Ledger:** The Lambda saves everything it finds (resource IDs, tags, 
   costs, and approval status) as a clean list inside Amazon DynamoDB.
4. **The Alert:** Amazon SNS immediately sends you an email summary showing 
   your total bill and a breakdown of non-compliant resources.
5. **The Safety Switch:** If a resource needs cleanup, the system pauses. It creates 
   a pending action inside AWS Systems Manager (SSM) Automation and waits.
6. **The Action:** Once you manually change the status to approved in your 
   database, SSM wakes up, runs the cleanup script safely, and sends a final confirmation.

---

## ⚙️ Services & Tools Used

* **AWS Lambda** — Runs the Python scanning scripts without needing a live server.
* **Amazon EventBridge** — Acts as a cron-job timer to trigger the daily check.
* **Amazon DynamoDB** — A fast NoSQL database that stores our compliance findings.
* **AWS Systems Manager (SSM)** — Handles the actual cleanup playbooks securely.
* **AWS Cost Explorer API** — Safely fetches exact billing numbers directly from AWS.
* **Amazon SNS** — Handles sending out the daily update and alert emails.
* **Terraform** — Automates the deployment so the entire platform can spin up with one command.

---

## ⚡ Challenges Faced & Real Solutions

### 1. Stopping Cost Waste Without Destroying Critical Systems
> ❌ **The Problem:** Setting up a script to automatically delete untagged resources 
> is incredibly dangerous. If a human forgets to tag a critical production database, 
> an fully automated script could destroy it instantly, causing massive downtime.
> 
> **The Solution:** I built a **"Human-in-the-Loop" safety gate**. The system only 
> identifies and logs issues; it defaults everything to a `pending` state. The actual 
> cleanup code inside AWS Systems Manager stays locked until an administrator explicitly 
> reviews the database and changes the flag to approved. Safety always comes before automation.

### 2. Testing Multi-Account Architecture for Free
> ❌ **The Problem:** In a real company, you manage separate AWS accounts for development, 
> staging, and production. Replicating this in a lab environment normally requires setting 
> up an AWS Organization with multiple active accounts, which quickly runs up high bills.
> 
> **The Solution:** I simulated a realistic multi-account control plane inside a single 
> AWS account using resource tagging boundaries (`Env: dev`, `Env: staging`, `Env: prod`). 
> The code treats these environments as isolated targets and maps permission access using 
> distinct IAM roles, proving the architecture scales out across real organizations while 
> remaining completely Free-Tier safe.

---

## 📸 Proof of Work & Execution Logs

<details>
  <summary>🔍 View Automated Trigger & State Registration Proof</summary>
  
  ### 1. Scheduled Governance Engine
  ![EventBridge Trigger](./proof-of-work/01-eventbridge-governance-cron.png)
  
  ### 2. State Logging Ledger
  ![DynamoDB State Registry](./proof-of-work/04-dynamodb-governance-state.png)
</details>

<details>
  <summary>✉️ View Stakeholder Notifications & Remediations</summary>
  
  ### 3. Cost Anomaly Alert
  ![SNS Compliance Alert](./proof-of-work/03-sns-email-finding-alert.png)
  
  ### 4. Secure Remediation Runbook Success
  ![SSM Automation Runbook](./proof-of-work/05-ssm-automation-success.png)
</details>


## 🚀 Deployment Guide

### Prerequisites
* Terraform installed locally ($\ge v1.5.0$)
* AWS CLI configured with administrator permissions

### Quick Start Commands
```bash
# Move into the terraform directory
cd Enterprise-AWS-Cost-Governance-and-FinOps-Automation-Platform/terraform

# Initialize providers locally without calling a remote state backend
terraform init -backend=false

# Double-check the configuration syntax for mistakes
terraform validate

# Spin up the entire governance platform automatically
terraform apply -auto-approve
