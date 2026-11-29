# Security Architecture

## Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      Client Request                          │
└──────────────────┬──────────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────────┐
│              Rate Limiting (Redis-backed)                   │
│              @rate_limit(limit, window, per_ip)             │
└──────────────────┬──────────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────────┐
│              JWT Verification (Bearer Token)                │
│              SecurityManager.verify_token()                 │
└──────────────────┬──────────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────────┐
│              RBAC Authorization                              │
│              require_admin / require_agent / get_current_user│
└──────────────────┬──────────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────────┐
│           Telephony Auth State Machine (L0 → L1 → L2)       │
│              SessionAuthRegistry + EphemeralOtpManager      │
└──────────────────┬──────────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────────┐
│              Business Logic Endpoint                         │
└─────────────────────────────────────────────────────────────┘
```

## Authentication Tiers Flow (Telephony)

```
Call Start (L0)
     │
     ▼
Identity Verification → L1_IDENTIFIED (CustomerRecord bound)
     │
     ▼
Step-up OTP Verification → L2_OTP_VERIFIED (120s TTL, max 3 attempts)
     │
     ▼
Sensitive Operations (transfer, beneficiary actions)
     │
     ▼
Call Disconnect → Reset to L0 / Remove session
```

## Security Boundaries

- **Public:** `/health`, `/ready`, `/live`, `/ping`, `POST /auth/login`
- **Authenticated:** All other API routes require valid JWT
- **Admin-only:** Admin management routes require `require_admin`
- **Agent+:** Agent routes require `require_agent` or admin

## Fail-Safe Behaviors

| Scenario | Behavior |
|----------|----------|
| JWT library missing + `AUTH_DISABLED=False` | `HTTP 500` |
| Redis down | Rate limiting fail-open (request proceeds) |
| Invalid JWT signature | `HTTP 401` |
| Expired JWT | `HTTP 401` with `WWW-Authenticate: Bearer` |
| Insufficient tier | `HTTP 403` |
| OTP max attempts exceeded | OTP purged, lockout status returned |
