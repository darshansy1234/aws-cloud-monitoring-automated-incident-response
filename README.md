
# AWS Cloud Monitoring & Automated Incident Response System

## Project Overview

This project implements an AWS-based cloud monitoring and automated incident diagnosis system.

It monitors an Ubuntu EC2 instance using Amazon CloudWatch, detects infrastructure issues through CloudWatch Alarms, sends email notifications using Amazon SNS, and automatically initiates diagnostic commands through AWS Lambda and AWS Systems Manager (SSM).

The main objective is to help cloud engineers detect infrastructure problems and investigate incidents faster through automated monitoring and diagnostic execution.

## Architecture

The following architecture illustrates the complete monitoring and incident diagnosis workflow.

```mermaid
flowchart TD
    A[Ubuntu EC2 Instance]

    subgraph EC2["EC2 Infrastructure"]
        B[Nginx]
        C[Gunicorn]
        D[Flask Application]
        E[CloudWatch Agent]
        F[SSM Agent]

        B --> C
        C --> D
    end

    A --> EC2

    E --> G[Amazon CloudWatch]
    G --> H[CloudWatch Alarms]

    H --> I[Amazon SNS]

    I --> J[Email Notification]
    I --> K[AWS Lambda Incident Handler]

    K --> L[AWS Systems Manager]
    L --> F
    F --> M[Diagnostic Commands]

    M --> N[Diagnostic Results]
```

## Technologies Used

### AWS Services
- Amazon EC2
- Amazon CloudWatch
- CloudWatch Agent
- CloudWatch Alarms
- Amazon SNS
- AWS Lambda
- AWS Systems Manager (SSM)
- AWS IAM

### Application and Infrastructure
- Python
- Flask
- Gunicorn
- Nginx
- Ubuntu Linux
- systemd
- Git
- GitHub

## Project Features

- EC2 infrastructure monitoring.
- CPU utilization monitoring.
- Memory utilization monitoring.
- Disk utilization monitoring.
- CloudWatch monitoring dashboard.
- Automated CloudWatch alarms.
- SNS email notifications.
- Lambda-based incident processing.
- Automated SSM diagnostic command execution.
- Linux application service health checks.
- Nginx service health checks.
- CPU, memory, disk, and uptime diagnostics.

## Monitoring Metrics

| Metric | Monitoring Service |
|---|---|
| CPU Utilization | Amazon CloudWatch |
| Memory Utilization | CloudWatch Agent |
| Disk Utilization | CloudWatch Agent |

## Incident Response Workflow

1. Amazon CloudWatch monitors EC2 infrastructure metrics.
2. CloudWatch Alarm detects a configured threshold breach.
3. Amazon SNS receives the alarm notification.
4. SNS sends an email notification.
5. SNS triggers the AWS Lambda incident handler.
6. Lambda processes the incident details.
7. Lambda sends diagnostic commands through AWS Systems Manager.
8. SSM executes the commands on the EC2 instance.
9. Diagnostic results are available in Systems Manager Run Command history.

## Automated Diagnostic Checks

The Lambda incident handler initiates read-only diagnostic commands to check:

- EC2 hostname.
- System uptime.
- Memory utilization.
- Disk utilization.
- Flask application service status.
- Nginx service status.
- CPU load and process information.

**Note:** This project automates incident detection and diagnosis. It does not automatically modify or repair infrastructure resources.

## Testing and Validation

The complete incident response workflow was tested using an actual CloudWatch alarm state transition.

Verified results:

- CloudWatch alarm successfully transitioned to ALARM.
- SNS email notification was received.
- Lambda successfully processed the alarm event.
- Lambda successfully dispatched SSM diagnostic commands.
- SSM Run Command completed successfully.
- Diagnostic output confirmed the application and Nginx services were active.
- CloudWatch alarm threshold was restored to its normal configured value after testing.

## Repository Structure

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
│       ├── cloudwatch-dashboard.png
│       ├── cloudwatch-alarm.png
│       ├── command-history.png
│       ├── lambda-incident-logs.png
│       └── ssm-diagnostic-success.png
│
├── .gitignore
└── README.md
```

## Security Considerations

- AWS credentials and access keys must never be committed to GitHub.
- Private keys and `.pem` files must not be uploaded.
- IAM roles are used for AWS service permissions.
- The Lambda function uses an environment variable named `INSTANCE_ID` to identify the target EC2 instance.
- IAM permissions should follow the principle of least privilege.

## Future Improvements

- Automated incident reporting.
- Additional CloudWatch monitoring alarms.
- Improved diagnostic result processing.
- Least-privilege IAM policy refinement.
- Controlled automated recovery actions.
- Enhanced monitoring dashboard.

## Author

**Darshan SY**

Aspiring AWS Cloud Engineer | Python | Linux | AWS | Cloud Monitoring

GitHub: https://github.com/darshansy1234


## Project Screenshots

### 1. CloudWatch Monitoring Dashboard

![CloudWatch Dashboard](docs/screenshots/cloudwatch-dashboard.png)

### 2. CloudWatch Alarms

![CloudWatch Alarms](docs/screenshots/cloudwatch-alarm.png)

### 3. SSM Command Execution History

![SSM Command History](docs/screenshots/command-history.png)

### 4. SSM Diagnostic Output

![SSM Diagnostic Success](docs/screenshots/ssm-diagnostic-success.png)

### 5. Lambda Incident Handler Logs

![Lambda Incident Logs](docs/screenshots/lambda-incident-logs.png)

## Documentation

- [Deployment Guide](docs/deployment.md)
- [AWS Architecture](docs/architecture.md)
- [Project Screenshots](docs/screenshots/)
