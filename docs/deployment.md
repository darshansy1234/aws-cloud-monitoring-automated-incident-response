
# AWS Cloud Monitoring & Automated Incident Response System

## 1. Project Overview

This guide explains how to deploy the AWS Cloud Monitoring and Automated Incident Response System.

The project monitors an EC2-hosted Flask application, detects infrastructure issues using Amazon CloudWatch alarms, sends notifications through Amazon SNS, and triggers AWS Lambda to start read-only diagnostics using AWS Systems Manager (SSM).

**Important:** This project automates incident detection and diagnostic command execution. It does not automatically repair or modify infrastructure.

## 2. Architecture

1. Nginx receives incoming HTTP requests.
2. Gunicorn forwards requests to the Flask application.
3. CloudWatch Agent collects memory and disk metrics.
4. Amazon CloudWatch monitors CPU, memory, and disk usage.
5. CloudWatch alarms detect threshold breaches.
6. Amazon SNS sends email notifications and invokes Lambda.
7. Lambda processes the alarm notification.
8. Lambda sends read-only diagnostic commands through SSM.
9. SSM Agent executes commands on the EC2 instance.
10. Diagnostic results are available in Systems Manager Run Command history.

## 3. Prerequisites

Before starting, make sure you have:

- An AWS account.
- Basic knowledge of EC2, IAM, CloudWatch, SNS, Lambda, and SSM.
- Git installed.
- An SSH client.
- An Ubuntu EC2 instance.
- An email address for SNS notifications.

This project was tested using Ubuntu on AWS EC2 in the Mumbai region (`ap-south-1`).

## 4. Launch and Configure EC2

1. Open the Amazon EC2 console.
2. Launch an Ubuntu EC2 instance.
3. Select an appropriate instance type.
4. Create or select a security group.
5. Allow SSH (port 22) only from your trusted IP.
6. Allow HTTP (port 80) if the application needs public access.
7. Attach an IAM instance role with:
   - `CloudWatchAgentServerPolicy`
   - `AmazonSSMManagedInstanceCore`

Connect to the instance:

```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

Replace the key filename and public IP with your actual values.

## 5. Clone the Repository

Clone the project:

```bash
git clone https://github.com/darshansy1234/aws-cloud-monitoring-automated-incident-response.git
```

Enter the repository:

```bash
cd aws-cloud-monitoring-automated-incident-response
```

Create the application directory:

```bash
sudo mkdir -p /home/ubuntu/cloud-monitoring-app
```

Copy the application files into the application directory:

```bash
sudo cp -r app/* /home/ubuntu/cloud-monitoring-app/
```

Set ownership:

```bash
sudo chown -R ubuntu:ubuntu /home/ubuntu/cloud-monitoring-app
```

## 6. Install Python Dependencies

Install the required packages:

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv nginx
```

Navigate to the application directory:

```bash
cd /home/ubuntu/cloud-monitoring-app
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Test the Flask application:

```bash
python app.py
```

Open another terminal and verify the health endpoint:

```bash
curl http://127.0.0.1:5000/health
```

Stop the test application using `Ctrl+C`.

## 7. Configure Gunicorn and systemd

Return to the repository root:

```bash
cd ~/aws-cloud-monitoring-automated-incident-response
```

Copy the systemd service file:

```bash
sudo cp config/cloud-monitoring.service /etc/systemd/system/cloud-monitoring.service
```

The service file assumes the application is located at:

`/home/ubuntu/cloud-monitoring-app`

Reload systemd:

```bash
sudo systemctl daemon-reload
```

Enable and start the service:

```bash
sudo systemctl enable cloud-monitoring
sudo systemctl start cloud-monitoring
```

Check service status:

```bash
sudo systemctl status cloud-monitoring
```

Useful commands:

```bash
sudo systemctl restart cloud-monitoring
sudo systemctl stop cloud-monitoring
sudo systemctl start cloud-monitoring
```

## 8. Configure Nginx

Copy the Nginx configuration:

```bash
sudo cp config/nginx-cloud-monitoring.conf /etc/nginx/sites-available/cloud-monitoring
```

Enable the configuration:

```bash
sudo ln -s /etc/nginx/sites-available/cloud-monitoring /etc/nginx/sites-enabled/cloud-monitoring
```

If the default Nginx site conflicts with this application, disable it:

```bash
sudo rm -f /etc/nginx/sites-enabled/default
```

Test the Nginx configuration:

```bash
sudo nginx -t
```

Restart and enable Nginx:

```bash
sudo systemctl restart nginx
sudo systemctl enable nginx
```

Verify:

```bash
curl http://127.0.0.1/
curl http://127.0.0.1/health
```

## 9. Configure CloudWatch Agent

Install the CloudWatch Agent using the official AWS instructions for Ubuntu.

The project configuration is located at:

`config/cloudwatch-agent-config.json`

From the repository root, copy it to the CloudWatch Agent configuration directory:

```bash
sudo mkdir -p /opt/aws/amazon-cloudwatch-agent/etc
sudo cp config/cloudwatch-agent-config.json /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json
```

Start the agent using the configuration:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
-a fetch-config \
-m ec2 \
-c file:/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json \
-s
```

Check agent status:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a status
```

Verify memory and disk metrics in CloudWatch under the `CWAgent` namespace.

## 10. Configure CloudWatch Dashboard and Alarms

Open the Amazon CloudWatch console.

Create a dashboard named:

`Cloud-Monitoring-Dashboard`

Add widgets for:

- EC2 CPU utilization.
- Memory utilization.
- Disk utilization.

Create CloudWatch alarms for:

**CPU alarm**
- Namespace: `AWS/EC2`
- Metric: `CPUUtilization`
- Statistic: Average
- Period: 5 minutes
- Threshold: Greater than 70%

**Memory alarm**
- Namespace: `CWAgent`
- Metric: `mem_used_percent`
- Threshold: Greater than 80%

Use suitable evaluation periods and configure the alarm actions to publish to the SNS topic.

Metric availability depends on the CloudWatch Agent configuration and successful metric reporting.

## 11. Configure Amazon SNS

1. Open Amazon SNS.
2. Create a Standard topic named `Cloud-Monitoring-Alerts`.
3. Create an email subscription.
4. Confirm the subscription using the email sent by AWS.
5. Configure the CloudWatch alarms to publish notifications to this topic.

Test the topic using the SNS console to verify email delivery.

## 12. Configure AWS Lambda

Create a Lambda function named:

`Cloud-Monitoring-Incident-Handler`

Recommended configuration:

- Runtime: Python 3.12
- Architecture: x86_64
- Handler: `lambda_function.lambda_handler`
- Timeout: 30 seconds
- Memory: 128 MB

Copy the code from:

`lambda/lambda_function.py`

Set the Lambda environment variable:

| Key | Value |
|---|---|
| `INSTANCE_ID` | Your EC2 instance ID |

`AWS_REGION` is automatically provided by Lambda. Do not configure it manually.

### Lambda execution role

Attach the AWS managed policy:

- `AWSLambdaBasicExecutionRole`

This allows Lambda to write logs to CloudWatch Logs.

Add a custom IAM policy that permits `ssm:SendCommand` for the diagnostic operation.

The policy should be restricted to:

- The `AWS-RunShellScript` Systems Manager document.
- The specific EC2 instance that receives the diagnostic commands.

SSM resource-level permissions can require additional document and instance resource ARN conditions. Validate the policy against your AWS region and account before deployment. Avoid granting unrestricted `ssm:*` permissions.

The Lambda function sends diagnostic commands and logs the returned SSM Command ID. It does not wait for the command to finish or retrieve its output.

## 13. Connect SNS to Lambda

1. Open the Lambda function.
2. Select Add trigger.
3. Choose SNS.
4. Select `Cloud-Monitoring-Alerts`.
5. Add the trigger.

Verify that the SNS topic has permission to invoke the Lambda function.

When a CloudWatch alarm enters the `ALARM` state:

- SNS sends an email notification.
- SNS invokes the Lambda function.
- Lambda processes the alarm message.
- Lambda dispatches read-only diagnostic commands through SSM.

## 14. Configure AWS Systems Manager

The EC2 instance must be managed by Systems Manager.

Verify the following:

- EC2 has an IAM role with `AmazonSSMManagedInstanceCore`.
- SSM Agent is installed and running.
- The instance has network connectivity to Systems Manager endpoints.

Open Systems Manager and check Fleet Manager or Managed Nodes to verify that the instance is online.

The Lambda function uses:

`AWS-RunShellScript`

The diagnostic commands inspect:

- Hostname.
- System uptime.
- Memory usage.
- Disk usage.
- Application service status.
- Nginx service status.
- CPU load.

These commands are intended for read-only diagnosis.

## 15. End-to-End Testing

Test the complete incident workflow.

1. Verify that the EC2 application is running.
2. Verify CloudWatch Agent metrics.
3. Verify that CloudWatch alarms are configured.
4. Confirm the SNS email subscription.
5. Confirm the SNS-to-Lambda trigger.
6. Trigger a test alarm using a controlled test condition.
7. Check that an email notification arrives.
8. Open CloudWatch Logs and inspect Lambda execution logs.
9. Find the SSM Command ID in the Lambda logs.
10. Open Systems Manager Run Command history.
11. Verify that the diagnostic command completed successfully.
12. Inspect the diagnostic output.

After testing, restore the intended alarm threshold and confirm that the alarm returns to its expected state.

## 16. Security Considerations

- Restrict SSH access to trusted IP addresses.
- Do not expose private keys or AWS access keys.
- Use IAM roles instead of hardcoded credentials.
- Apply least-privilege IAM permissions.
- Keep the EC2 operating system and packages updated.
- Avoid publishing account IDs, private IPs, public IPs, ARNs, or sensitive logs in screenshots.
- Keep diagnostic commands read-only.
- Monitor AWS costs.

## 17. Cost Considerations

AWS services used in this project may incur charges depending on region, usage, and account eligibility.

Monitor costs for:

- EC2 instances.
- EBS volumes.
- CloudWatch metrics, alarms, dashboards, and logs.
- SNS notifications.
- Lambda invocations.
- Systems Manager usage where applicable.

Stopping an EC2 instance stops its instance compute charges, but attached EBS volumes and other services may continue to incur charges.

Check AWS Billing and Cost Explorer after testing.

## 18. Repository Structure

```text
aws-cloud-monitoring-automated-incident-response/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── lambda/
│   └── lambda_function.py
│
├── config/
│   ├── cloudwatch-agent-config.json
│   ├── nginx-cloud-monitoring.conf
│   └── cloud-monitoring.service
│
├── docs/
│   ├── architecture.md
│   ├── deployment.md
│   └── screenshots/
│
├── .gitignore
└── README.md
```

## 19. Project Repository

GitHub:

https://github.com/darshansy1234/aws-cloud-monitoring-automated-incident-response

## 20. Author

**Darshan SY**

AWS Cloud Monitoring & Automated Incident Response System

GitHub: https://github.com/darshansy1234
