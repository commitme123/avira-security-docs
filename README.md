# AVIRA Security Features Documentation

This repository documents the security architecture and implementation for AVIRA microservices. It covers JWT authentication with RBAC, multi-tier telephony authentication state machine, ephemeral OTP lifecycle, Arabic beneficiary disambiguation, rate limiting, and shared health/monitoring utilities.

> **Note:** This is a documentation-only repository. Implementation code lives in the AVIRA services repository under `src/shared/`.

## Table of Contents

- [Overview](#overview)
- [Security Features](#security-features)
- [Repository Structure](#repository-structure)
- [Quick Start](#quick-start)
- [Authentication & RBAC](#authentication--rbac)
- [Telephony Authentication State Machine](#telephony-authentication-state-machine)
- [Ephemeral OTP Lifecycle](#ephemeral-otp-lifecycle)
- [Arabic Beneficiary Disambiguation](#arabic-beneficiary-disambiguation)
- [Rate Limiting](#rate-limiting)
- [Health Checks & Models](#health-checks--models)
- [Configuration Reference](#configuration-reference)
- [Security Invariants](#security-invariants)
- [License](#license)

## Overview

AVIRA is a suite of banking/telephony microservices that require consistent security controls across all services. The shared security layer lives in `src/shared/` and provides:

| Feature | File | Purpose |
|---------|------|---------|
| JWT Auth + RBAC | `security.py`, `auth_endpoints.py` | Token issuance, verification, admin/agent/user roles |
| Auth State Machine | `auth_state.py` | L0/L1/L2 telephony session tiers, session registry |
| Ephemeral OTP | `auth_state.py` | 4-digit OTP with 120s TTL, max 3 attempts, single-use |
| Arabic Disambiguation | `auth_state.py` | Spoken Arabic OTP normalization, beneficiary resolution |
| Rate Limiting | `rate_limit.py` | Redis-backed sliding window rate limiter |
| Health & Models | `health.py`, `models.py` | `/health`, `/ready`, `/live`, `/ping`, shared Pydantic models |
| Configuration | `config.py` | Centralized Pydantic settings with validation |

## Security Features

### 1. JWT Authentication & Role-Based Access Control

- Issues signed JWTs (`HS256`) with `sub`, `role`, `exp`, `iat`, `iss` claims
- FastAPI dependencies: `get_current_user`, `require_admin`, `require_agent`, `optional_auth`
- Dev bypass via `AUTH_DISABLED` setting (local development only)
- Login endpoint: `POST /auth/login` returns `access_token`, `token_type`, `expires_in`, `role`
- User info endpoint: `GET /auth/me`

### 2. Telephony Authentication State Machine (L0 → L1 → L2)

Three authentication tiers for voice/telephony sessions:

| Tier | Name | Meaning |
|------|------|---------|
| `L0` | `UNAUTHENTICATED` | Caller not yet identified |
| `L1` | `IDENTIFIED` | Caller identity verified against customer record |
| `L2` | `OTP_VERIFIED` | Caller completed step-up OTP verification |

Transitions are monotonic and validated:
- `L0 → L1`: requires valid `CustomerRecord`
- `L1 → L2`: requires L1 with bound customer; direct `L0 → L2` raises `InvalidTierTransitionError`
- Sessions can be reset to `L0` on call disconnect

### 3. Ephemeral OTP Lifecycle

- 4-digit numeric passcode per session
- 120-second TTL (configurable)
- Maximum 3 failed attempts before lockout and invalidation
- Single-use: consumed on successful verification
- Constant-time comparison via `hmac.compare_digest`
- Deterministic code `7519` available for testing/Scenario 01

### 4. Spoken Arabic OTP Normalization & Beneficiary Disambiguation

- Normalizes spoken Arabic digit words ("سبعة، خمسة، واحد، تسعة" → `7519`)
- Handles Eastern Arabic numerals ("٧٥١٩" → `7519`)
- Strips telephony courtesy phrases ("لحظة واحدة", "وصل الرمز", etc.)
- Resolves beneficiaries by:
  1. Ordinal position ("الأولى", "الثانية")
  2. Account ending digits (>= 4 digits, excluding monetary amounts)
  3. Name token matching with Gulf dialect carrier verb stripping

### 5. Rate Limiting

- Redis-backed sliding window counter
- Configurable limit and window (default: 100 requests per 60 seconds)
- Per-IP or per-token (Authorization header) limiting
- Fail-open if Redis is unavailable
- Returns `429 Too Many Requests` with `Retry-After` header

## Repository Structure

```text
avira-security-docs/
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── .gitignore
├── docs/
│   ├── overview.md
│   ├── configuration.md
│   ├── authentication/
│   │   ├── jwt-rbac.md
│   │   ├── auth-state-machine.md
│   │   ├── otp-lifecycle.md
│   │   └── auth-endpoints.md
│   ├── rate-limiting.md
│   ├── beneficiary-disambiguation.md
│   └── health-monitoring.md
├── examples/
│   ├── jwt-usage.py
│   ├── rate-limit-usage.py
│   └── auth-state-usage.py
└── architecture/
    └── security-architecture.md
```

## Quick Start

### Prerequisites

- Python 3.10+
- FastAPI
- PyJWT (`pip install pyjwt`)
- Redis (for rate limiting, optional)

### Install

```bash
pip install fastapi pyjwt redis pydantic pydantic-settings
```

### Example: Protected Endpoint

```python
from fastapi import FastAPI, Depends
from src.shared.security import get_current_user, require_admin

app = FastAPI()

@app.get("/protected")
async def protected(user: dict = Depends(get_current_user)):
    return {"user": user["sub"], "role": user["role"]}

@app.get("/admin")
async def admin_only(user: dict = Depends(require_admin)):
    return {"message": "admin access granted"}
```

### Example: Rate Limited Endpoint

```python
from src.shared.rate_limit import rate_limit

@app.get("/endpoint")
@rate_limit(limit=100, window=60)
async def endpoint(request: Request):
    return {"ok": True}
```

### Example: Telephony Auth State Machine

```python
from src.shared.auth_state import (
    get_or_create_session_auth,
    elevate_to_l1,
    elevate_to_l2,
    require_tier,
    AuthTier,
)

# Create session at L0
session = get_or_create_session_auth("call-123")
assert session.tier == AuthTier.L0_UNAUTHENTICATED

# Elevate to L1 after identity verification
session = elevate_to_l1("call-123", customer_record)
assert session.tier == AuthTier.L1_IDENTIFIED

# Elevate to L2 after OTP verification
session = elevate_to_l2("call-123")
assert session.tier == AuthTier.L2_OTP_VERIFIED

# Enforce tier on operations
require_tier("call-123", AuthTier.L2_OTP_VERIFIED, action_name="transfer_funds")
```

## Authentication & RBAC

See [`docs/authentication/jwt-rbac.md`](docs/authentication/jwt-rbac.md) for full details on token creation, verification, dependencies, and the demo login flow.

## Telephony Authentication State Machine

See [`docs/authentication/auth-state-machine.md`](docs/authentication/auth-state-machine.md) for L0/L1/L2 tier definitions, transitions, and the `SessionAuthRegistry` thread-safe registry.

## Ephemeral OTP Lifecycle

See [`docs/authentication/otp-lifecycle.md`](docs/authentication/otp-lifecycle.md) for OTP generation, verification, TTL, lockout, and single-use consumption.

## Arabic Beneficiary Disambiguation

See [`docs/beneficiary-disambiguation.md`](docs/beneficiary-disambiguation.md) for spoken Arabic OTP normalization, Gulf dialect preprocessing, and beneficiary resolution logic.

## Rate Limiting

See [`docs/rate-limiting.md`](docs/rate-limiting.md) for the Redis-backed decorator, fail-open behavior, and `429` response handling.

## Health Checks & Models

See [`docs/health-monitoring.md`](docs/health-monitoring.md) for `/health`, `/ready`, `/live`, `/ping`, and shared Pydantic response models.

## Configuration Reference

See [`docs/configuration.md`](docs/configuration.md) for all `Settings` fields, validators, and environment variables.

## Security Invariants

1. **JWT fails closed:** Invalid or expired tokens raise `401 Unauthorized`. `/health`, `/ready`, `/live`, `/ping` remain unauthenticated.
2. **Auth tier monotonic:** Sessions only move `L0 → L1 → L2`. Direct `L0 → L2` raises `InvalidTierTransitionError`.
3. **OTP single-use:** Consumed on success, purged from store immediately.
4. **Rate limit fail-open:** If Redis is down, requests proceed without limiting.
5. **Dev bypass only:** `AUTH_DISABLED=True` must never be used in production.

## License

MIT License. See `LICENSE` for details.
