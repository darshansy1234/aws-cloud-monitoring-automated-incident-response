import json
import logging
import os
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

REGION = os.environ.get("AWS_REGION", "ap-south-1")
INSTANCE_ID = os.environ.get("INSTANCE_ID")

ssm = boto3.client("ssm", region_name=REGION)


def run_diagnostics():
    if not INSTANCE_ID:
        raise ValueError("INSTANCE_ID environment variable is not configured")

    commands = [
        'echo "===== HOSTNAME ====="',
        "hostname",
        'echo "===== UPTIME ====="',
        "uptime",
        'echo "===== MEMORY ====="',
        "free -h",
        'echo "===== DISK ====="',
        "df -h /",
        'echo "===== APPLICATION SERVICE ====="',
        "systemctl is-active cloud-monitoring || true",
        'echo "===== NGINX SERVICE ====="',
        "systemctl is-active nginx || true",
        'echo "===== CPU LOAD ====="',
        "top -bn1 | head -n 5"
    ]

    response = ssm.send_command(
        InstanceIds=[INSTANCE_ID],
        DocumentName="AWS-RunShellScript",
        Parameters={"commands": commands},
        TimeoutSeconds=60,
        Comment="Automated read-only incident diagnostics"
    )

    return response["Command"]["CommandId"]


def lambda_handler(event, context):
    logger.info("Incident Handler Started")

    try:
        records = event.get("Records", [])
        processed = 0

        for record in records:
            sns = record.get("Sns", {})
            message = sns.get("Message", "")

            try:
                alarm_data = json.loads(message)
            except (json.JSONDecodeError, TypeError):
                alarm_data = {
                    "AlarmName": "SNS-Notification",
                    "NewStateValue": "MESSAGE",
                    "NewStateReason": str(message),
                    "Region": REGION,
                    "StateChangeTime": sns.get("Timestamp", "Unknown")
                }

            incident = {
                "incident": "AWS Monitoring Alert",
                "alarm_name": alarm_data.get("AlarmName", "Unknown"),
                "alarm_state": alarm_data.get("NewStateValue", "Unknown"),
                "reason": alarm_data.get("NewStateReason", "Not provided"),
                "region": alarm_data.get("Region", REGION),
                "timestamp": alarm_data.get("StateChangeTime", "Unknown")
            }

            logger.info("INCIDENT DETAILS: %s", json.dumps(incident))

            if incident["alarm_state"] == "ALARM":
                logger.info("ALARM DETECTED - Starting SSM diagnostics")

                command_id = run_diagnostics()

                logger.info(
                    "SSM diagnostics dispatched successfully: %s",
                    command_id
                )
            else:
                logger.info("No ALARM state. Diagnostics not started.")

            processed += 1

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Incident processed successfully",
                "records_processed": processed
            })
        }

    except Exception:
        logger.exception("Incident processing failed")
        raise
