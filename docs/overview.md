# Security Overview

AVIRA microservices share a common security layer located in `src/shared/`. This document provides a high-level summary of each security control and where it is implemented.

## Components

| Component | File | Responsibility |
|-----------|------|----------------|
| Configuration | `src/shared/config.py` | Centralized Pydantic `Settings` with validation |
| JWT Security | `src/shared/security.py` | Token creation, verification, FastAPI dependencies |
| Auth Endpoints | `src/shared/auth_endpoints.py` | `POST /auth/login`, `GET /auth/me` |
| Auth State Machine | `src/shared/auth_state.py` | L0/L1/L2 tiers, session registry, OTP manager, Arabic disambiguation |
| Rate Limiting | `src/shared/rate_limit.py` | Redis-backed sliding window decorator |
| Health & Models | `src/shared/health.py`, `src/shared/models.py` | Health probes and shared Pydantic models |
| Logging | `src/shared/logging.py` | Structured service logging |

## Data Flow

```
Client Request
     ↓
[Rate Limiting Decorator] → [JWT Verification Middleware] → [Route Handler]
     ↓
[Auth State Machine Tier Check] → [Business Logic]
     ↓
[Health Check Response] (unauthenticated endpoints)
```

## Security Principles

- **Fail closed:** Invalid or missing credentials result in `401`/`403` unless the endpoint is explicitly unauthenticated.
- **Least privilege:** Admin endpoints require `require_admin`; agent endpoints require `require_agent` or higher.
- **Defense in depth:** Rate limiting + JWT + tier-based authorization + OTP step-up for sensitive telephony operations.
- **Observable:** All services expose `/health`, `/ready`, `/live`, and `/ping` for Kubernetes probes and monitoring.
