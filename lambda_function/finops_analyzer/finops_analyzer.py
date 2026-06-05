import os
import boto3
from datetime import datetime, timedelta

# -------------------------
# AWS CLIENTS
# -------------------------
ec2 = boto3.client("ec2")
ce = boto3.client("ce")
dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")
ssm = boto3.client("ssm")

# -------------------------
# DYNAMIC CONSTANTS (Fetched from Terraform variables)
# -------------------------
FINDINGS_TABLE = os.environ.get("DYNAMODB_TABLE", "FinOps-Governance-Findings")
SNS_TOPIC_ARN = os.environ.get("SNS_TOPIC_ARN")
SSM_DOCUMENT_NAME = "EC2_Cleanup_Handler"

REQUIRED_TAGS = ["Owner", "Team", "Environment", "CostCenter"]

table = dynamodb.Table(FINDINGS_TABLE)

# -------------------------
# STEP 2: COST & WASTE DETECTION
# -------------------------

def detect_stopped_ec2():
    findings = []
    response = ec2.describe_instances(
        Filters=[{"Name": "instance-state-name", "Values": ["stopped"]}]
    )
    for r in response.get("Reservations", []):
        for i in r.get("Instances", []):
            findings.append({
                "ResourceId": i["InstanceId"],
                "IssueType": "STOPPED_EC2"
            })
    return findings

def detect_unattached_ebs():
    findings = []
    response = ec2.describe_volumes(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    for v in response.get("Volumes", []):
        findings.append({
            "ResourceId": v["VolumeId"],
            "IssueType": "UNATTACHED_EBS"
        })
    return findings

def fetch_cost_summary():
    end = datetime.utcnow().date()
    start = end - timedelta(days=7)
    
    try:
        response = ce.get_cost_and_usage(
            TimePeriod={
                "Start": start.strftime("%Y-%m-%d"),
                "End": end.strftime("%Y-%m-%d")
            },
            Granularity="DAILY",
            Metrics=["UnblendedCost"]
        )
        return response.get("ResultsByTime", [])
    except Exception as e:
        print(f"[WARNING] Could not fetch Cost Explorer data: {e}")
        return []

# -------------------------
# STEP 3: TAG COMPLIANCE
# -------------------------

def check_missing_tags(tags):
    existing = {t["Key"] for t in tags} if tags else set()
    return [t for t in REQUIRED_TAGS if t not in existing]

def tag_compliance_findings():
    findings = []
    response = ec2.describe_instances()
    for r in response.get("Reservations", []):
        for i in r.get("Instances", []):
            missing = check_missing_tags(i.get("Tags", []))
            if missing:
                findings.append({
                    "ResourceId": i["InstanceId"],
                    "IssueType": "MISSING_TAGS",
                    "MissingTags": missing
                })
    return findings

# -------------------------
# STEP 4: STATEFUL FINDINGS
# -------------------------

def upsert_finding(resource_id, issue_type, missing_tags=None):
    now = datetime.utcnow().isoformat()
    
    existing = table.get_item(Key={"resourceId": resource_id})
    
    if "Item" not in existing:
        table.put_item(
            Item={
                "resourceId": resource_id,
                "IssueType": issue_type,
                "DetectedDate": now,
                "Status": "OPEN",
                "Approved": False,
                "MissingTags": missing_tags or []
            }
        )
    else:
        table.update_item(
            Key={"resourceId": resource_id},
            UpdateExpression="SET DetectedDate = :d, IssueType = :i",
            ExpressionAttributeValues={":d": now, ":i": issue_type}
        )

# -------------------------
# STEP 5: APPROVAL CHECK
# -------------------------

def is_approved(resource_id):
    response = table.get_item(Key={"resourceId": resource_id})
    item = response.get("Item")
    return item and item.get("Approved", False)

# -------------------------
# STEP 6: DRY-RUN REMEDIATION (SSM)
# -------------------------

def trigger_dry_run_ssm(resource_id, issue_type):
    print(f"[DRY-RUN] Triggering SSM for {resource_id} ({issue_type})")
    try:
        ssm.start_automation_execution(
            DocumentName=SSM_DOCUMENT_NAME,
            Parameters={
                "ResourceId": [resource_id],
                "IssueType": [issue_type]
            }
        )
    except Exception as e:
        print(f"[ERROR] Failed to initiate SSM Automation: {e}")

# -------------------------
# STEP 7: SNS ALERTING
# -------------------------

def send_sns_summary(waste_count, tag_count, cost_summary):
    if not SNS_TOPIC_ARN:
        print("[WARNING] SNS Topic ARN env var is missing. Skipping notification.")
        return

    total_cost = 0.0
    for day in cost_summary:
        try:
            total_cost += float(day["Total"]["UnblendedCost"]["Amount"])
        except KeyError:
            continue

    message = (
        "FinOps Governance Summary\n\n"
        f"Waste findings detected: {waste_count}\n"
        f"Tag compliance violations: {tag_count}\n"
        f"Last 7 days cost: ${total_cost:.4f}\n\n"
        "Mode: DRY-RUN | Approval-Gated | Zero-Risk"
    )

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject="FinOps Governance Alert",
        Message=message
    )

# -------------------------
# LAMBDA HANDLER
# -------------------------

def lambda_handler(event, context):
    print("==== FINOPS GOVERNANCE ENGINE STARTED ====")

    waste_findings = detect_stopped_ec2() + detect_unattached_ebs()
    tag_findings = tag_compliance_findings()
    cost_summary = fetch_cost_summary()

    for f in waste_findings:
        upsert_finding(f["ResourceId"], f["IssueType"])
        if is_approved(f["ResourceId"]):
            trigger_dry_run_ssm(f["ResourceId"], f["IssueType"])
        else:
            print(f"Awaiting approval for {f['ResourceId']} ({f['IssueType']})")

    for f in tag_findings:
        upsert_finding(
            f["ResourceId"],
            f["IssueType"],
            missing_tags=f["MissingTags"]
        )
        if is_approved(f["ResourceId"]):
            trigger_dry_run_ssm(f["ResourceId"], f["IssueType"])
        else:
            print(f"Awaiting approval for {f['ResourceId']} ({f['IssueType']})")

    send_sns_summary(
        waste_count=len(waste_findings),
        tag_count=len(tag_findings),
        cost_summary=cost_summary
    )

    print("==== FINOPS GOVERNANCE COMPLETED (SAFE & DRY-RUN) ====")

    return {
        "status": "SUCCESS",
        "waste_findings": len(waste_findings),
        "tag_violations": len(tag_findings)
    }