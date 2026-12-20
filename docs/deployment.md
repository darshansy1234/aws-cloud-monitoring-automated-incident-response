
# Deployment Guide
## AWS Cloud Monitoring & Automated Incident Response System

This guide explains how to deploy the AWS Cloud Monitoring and Automated Incident Diagnosis System.

## 1. Prerequisites

Before starting, ensure you have:

- AWS account
- Basic AWS IAM knowledge
- Ubuntu EC2 instance
- Python 3
- Git
- AWS Systems Manager Agent
- AWS CLI (optional)

AWS Region used in this project: `ap-south-1` (Mumbai).

## 2. Launch EC2 Instance

1. Open AWS Management Console.
2. Navigate to Amazon EC2.
3. Launch an Ubuntu Server instance.
4. Select a suitable instance type.
5. Configure the security group.
6. Allow HTTP traffic on port 80.
7. Allow SSH traffic on port 22 from your trusted IP.
8. Attach an IAM instance role.

### Required EC2 IAM Permissions

Attach these AWS managed policies to the EC2 instance role:

- CloudWatchAgentServerPolicy
- AmazonSSMManagedInstanceCore

Use least-privilege permissions in production environments.

## 3. Connect to EC2

Connect to your Ubuntu EC2 instance using SSH.

Update packages:

```bash
sudo apt update
sudo apt upgrade -y
```

Install required packages:

```bash
sudo apt install python3 python3-pip python3-venv nginx git -y
```

## 4. Deploy Flask Application

Clone the repository:

```bash
git clone https://github.com/darshansy1234/aws-cloud-monitoring-automated-incident-response.git
```

Navigate to the application:

```bash
cd aws-cloud-monitoring-automated-incident-response/app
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

## 5. Configure Gunicorn and systemd

Configure Gunicorn to serve the Flask application on:

`127.0.0.1:5000`

Create a systemd service using the deployment configuration in:

`config/cloud-monitoring.service`

Adjust the `WorkingDirectory`, `User`, and `ExecStart` paths to match your EC2 deployment directory.

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable cloud-monitoring
sudo systemctl start cloud-monitoring
```

Verify:

```bash
sudo systemctl status cloud-monitoring
```

## 6. Configure Nginx

Use the Nginx configuration provided in:

`config/nginx-cloud-monitoring.conf`

Configure Nginx as a reverse proxy to Gunicorn.

Test the configuration:

```bash
sudo nginx -t
```

Restart Nginx:

```bash
sudo systemctl restart nginx
sudo systemctl enable nginx
```

Verify:

```bash
sudo systemctl status nginx
```

## 7. Configure Amazon CloudWatch Agent

Install the CloudWatch Agent on the EC2 instance using the official AWS installation instructions.

Use the configuration file:

`config/cloudwatch-agent-config.json`

The agent collects:

- Memory utilization
- Disk utilization

Start the CloudWatch Agent using the configured file:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
-a fetch-config \
-m ec2 \
-c file:/path/to/cloudwatch-agent-config.json \
-s
```

Replace `/path/to/cloudwatch-agent-config.json` with the actual configuration file path.

Verify the agent status:

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a status
```

## 8. Configure CloudWatch Dashboard and Alarms

Open Amazon CloudWatch.

Create a dashboard with:

- EC2 CPU utilization
- Memory utilization
- Disk utilization

Create CloudWatch alarms for:

- High CPU utilization
- High memory utilization

Configure suitable thresholds and evaluation periods for your environment.

## 9. Configure Amazon SNS

1. Open Amazon SNS.
2. Create a standard SNS topic.
3. Add an email subscription.
4. Confirm the subscription using the email confirmation link.
5. Configure CloudWatch alarms to publish notifications to this topic.

## 10. Configure AWS Lambda Incident Handler

Create a Lambda function using Python 3.12.

Upload the code from:

`lambda/lambda_function.py`

Configure the handler:

`lambda_function.lambda_handler`

Set the environment variables:

| Variable | Description |
|---|---|
| INSTANCE_ID | Target EC2 instance ID |

Note: AWS Lambda automatically provides the AWS_REGION environment variable.
- AWSLambdaBasicExecutionRole
- Required Systems Manager diagnostic permissions

The Lambda function uses Systems Manager Run Command to dispatch read-only diagnostic commands.

## 11. Connect SNS to Lambda

1. Open the Lambda function.
2. Add an SNS trigger.
3. Select the SNS topic created earlier.
4. Save the trigger configuration.
5. Verify that Lambda has permission to receive SNS events.

## 12. Configure Systems Manager

Ensure that:

- SSM Agent is installed and running on EC2.
- The EC2 instance has the AmazonSSMManagedInstanceCore role policy.
- The instance is registered as a managed node.
- The instance can communicate with Systems Manager endpoints.

Use AWS Systems Manager Run Command to verify diagnostic execution.

## 13. End-to-End Testing

Test the complete workflow:

1. Verify EC2 application availability.
2. Verify CloudWatch metrics.
3. Verify CloudWatch dashboard.
4. Verify alarm configuration.
5. Verify SNS email subscription.
6. Trigger a controlled CloudWatch alarm test.
7. Confirm SNS email notification.
8. Confirm Lambda invocation.
9. Confirm SSM diagnostic command execution.
10. Verify diagnostic output.

Restore the normal alarm threshold after testing.

## 14. Security Considerations

- Never upload AWS credentials or private keys to GitHub.
- Use IAM roles instead of hardcoded credentials.
- Restrict SSH access to trusted IP addresses.
- Apply least-privilege IAM permissions.
- Keep operating system packages updated.
- Use read-only diagnostic commands.
- Review AWS resource costs regularly.

## 15. Project Repository

GitHub Repository:

https://github.com/darshansy1234/aws-cloud-monitoring-automated-incident-response

---

**Author:** Darshan SY

**Project:** AWS Cloud Monitoring & Automated Incident Response System
