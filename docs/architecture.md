
# AWS Cloud Monitoring Architecture

## Architecture Diagram

```mermaid
flowchart TD
    A[EC2 Ubuntu Server]

    subgraph EC2["AWS EC2 Infrastructure"]
        B[Flask Application]
        C[Gunicorn]
        D[Nginx]
        E[CloudWatch Agent]
        F[SSM Agent]

        D --> C
        C --> B
    end

    A --- EC2

    E --> G[Amazon CloudWatch]
    G --> H[CloudWatch Alarms]

    H --> I[Amazon SNS]

    I --> J[Email Notification]
    I --> K[AWS Lambda Incident Handler]

    K --> L[AWS Systems Manager]
    L --> F
    F --> M[Diagnostic Commands on EC2]

    M --> N[Diagnostic Results]
```
