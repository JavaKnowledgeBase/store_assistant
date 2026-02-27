# Architecture Diagrams

This document captures the current deployment model (Docker local) and the target production model (AWS).

## 1) Current Architecture (Docker Compose)

```mermaid
flowchart LR
    U[User Browser / Tablet / Mobile] --> FE[Frontend React App<br/>:5173]
    FE --> BE[Backend API FastAPI<br/>:8000]

    BE --> ING[Ingestion Service<br/>:8010]
    BE --> ETL[ETL Service<br/>:8020]
    BE --> FS[Feature Store Service<br/>:8030]
    BE --> REDIS[(Redis<br/>:6379)]
    BE --> PG[(Postgres<br/>:5432)]

    subgraph Docker_Network[Docker Compose Network]
        FE
        BE
        ING
        ETL
        FS
        REDIS
        PG
    end
```

### Notes
- Backend acts as orchestration gateway for async pipeline workflows.
- Redis stores pipeline job state (`pipeline:job:{job_id}`) with TTL.
- Postgres is available for transactional and future analytical persistence.

## 2) Target Production Architecture (AWS)

```mermaid
flowchart TD
    Users[Web / iOS / Android / Desktop Clients] --> CF[CloudFront + WAF]
    CF --> ALB[Application Load Balancer]

    ALB --> ECSFE[ECS Service: Frontend]
    ALB --> ECSBE[ECS Service: Backend API]

    ECSBE --> ECSING[ECS Service: Ingestion]
    ECSBE --> ECSETL[ECS Service: ETL]
    ECSBE --> ECSFS[ECS Service: Feature Store]

    ECSBE --> REDISAWS[(ElastiCache Redis)]
    ECSBE --> RDS[(RDS PostgreSQL)]

    ECSING --> S3[(S3 Raw Zone)]
    ECSETL --> S3C[(S3 Curated Zone)]
    ECSETL --> GLUE[AWS Glue / EMR / Batch Jobs]
    ECSFS --> REDISAWS
    ECSFS --> RDS

    GLUE --> S3C
    ECSBE --> CW[CloudWatch Logs + Metrics]
    ECSING --> CW
    ECSETL --> CW
    ECSFS --> CW

    subgraph VPC[VPC Private Subnets]
      ECSFE
      ECSBE
      ECSING
      ECSETL
      ECSFS
      REDISAWS
      RDS
    end
```

### AWS Production Guidance
- Compute: ECS Fargate for each microservice (or EKS if you need advanced orchestration).
- Edge/security: CloudFront + AWS WAF + ACM TLS certs.
- Data:
  - Redis job/cache state in ElastiCache.
  - System-of-record in RDS PostgreSQL.
  - Raw/curated data in S3.
- Networking:
  - Public subnets for ALB only.
  - Private subnets for services and data stores.
  - Security groups enforcing service-to-service least privilege.
- Operations:
  - CloudWatch for logs/metrics/alarms.
  - AWS X-Ray or OpenTelemetry for tracing.
  - Secrets Manager / SSM Parameter Store for credentials.
- CI/CD:
  - Build images in GitHub Actions or CodeBuild.
  - Push to ECR.
  - Deploy via ECS rolling updates or blue/green (CodeDeploy).

## 3) Deployment Evolution Path

1. Current: Single-host Docker Compose.
2. Short term: ECS Fargate + ElastiCache + RDS + ALB.
3. Mid term: Add async queue (SQS) and worker autoscaling for ETL/ML jobs.
4. Long term: Add model registry + feature store hardening + multi-tenant isolation controls.
