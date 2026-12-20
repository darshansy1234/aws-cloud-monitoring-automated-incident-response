# AWS Cloud Monitoring & Automated Incident Response System

## Project Overview

This project implements an AWS-based cloud monitoring and automated incident diagnosis system.

It monitors EC2 infrastructure using Amazon CloudWatch, detects abnormal conditions through CloudWatch Alarms, sends email notifications through Amazon SNS, and automatically initiates diagnostic commands using AWS Lambda and AWS Systems Manager (SSM).

The system helps cloud engineers identify infrastructure issues faster through automated monitoring and diagnostic execution.

## Architecture

EC2 Ubuntu Server
       |
       | CloudWatch Agent
       v
Amazon CloudWatch
       |
       | CloudWatch Alarms
       v
Amazon SNS
       |
       | Trigger
       v
AWS Lambda
       |
       | Send diagnostic commands
       v
AWS Systems Manager (SSM)
       |
       v
EC2 Diagnostic Results

SNS also sends email notifications to the subscribed email address.

## Technologies Used

- AWS EC2
- Amazon CloudWatch
- CloudWatch Agent
- CloudWatch Alarms
- Amazon SNS
- AWS Lambda
- AWS Systems Manager (SSM)
- AWS IAM
- Python
- Flask
- Gunicorn
- Nginx
- Linux Ubuntu
- systemd
- Git and GitHub

## Project Features

- EC2 CPU monitoring.
- Memory utilization monitoring.
- Disk utilization monitoring.
- CloudWatch monitoring dashboard.
- Automated CPU and memory alarms.
- SNS email notifications.
- Lambda-based incident processing.
- Automated SSM diagnostic command execution.
- Linux service health checks.
- Disk, memory, uptime and CPU diagnostics.

## Monitoring Metrics

| Metric | Monitoring Service |
|---|---|
| CPU Utilization | Amazon CloudWatch |
| Memory Utilization | CloudWatch Agent |
| Disk Utilization | CloudWatch Agent |

## Incident Response Workflow

1. CloudWatch monitors EC2 infrastructure metrics.
2. CloudWatch Alarm detects a threshold breach.
3. SNS sends an alert notification.
4. SNS triggers the Lambda incident handler.
5. Lambda processes the alarm details.
6. Lambda sends diagnostic commands through SSM.
7. SSM executes diagnostic commands on the EC2 instance.
8. Diagnostic results are available in Systems Manager Run Command history.

## Diagnostic Checks

The automated diagnostic script checks:

- Hostname
- System uptime
- Memory utilization
- Disk utilization
- Flask application service status
- Nginx service status
- CPU load and process information

The project performs automated diagnosis, not automatic infrastructure remediation.

## Repository Structure

```text
aws-cloud-monitoring-automated-incident-response/
|
|-- app/
|   |-- app.py
|   |-- requirements.txt
|
|-- lambda/
|   |-- lambda_function.py
|
|-- config/
|   |-- cloudwatch-agent-config.json
|   |-- nginx-cloud-monitoring.conf
|   |-- cloud-monitoring.service
|
|-- docs/
|   |-- screenshots/
|
|-- README.md
