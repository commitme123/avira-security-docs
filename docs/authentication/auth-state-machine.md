# Telephony Authentication State Machine

File: `src/shared/auth_state.py`

## Authentication Tiers

| Tier | Constant | Description |
|------|----------|-------------|
| L0 | `L0_UNAUTHENTICATED` | Caller not yet identified |
| L1 | `L1_IDENTIFIED` | Caller identity verified against customer record |
| L2 | `L2_OTP_VERIFIED` | Caller completed step-up OTP verification |

## SessionAuthState

Pydantic model tracking per-session auth:

- `session_id` — unique telephony call identifier
- `tier` — current `AuthTier`
- `customer` — optional `CustomerRecord` (populated at L1/L2)
- `authenticated_at` — UTC timestamp when L1 succeeded
- `otp_verified_at` — UTC timestamp when L2 succeeded
- `pending_transfer` — staged transfer parameters
- `metadata` — call metadata (ANI, language, channel)

Properties:
- `is_authenticated` — `True` if tier >= L1
- `is_otp_verified` — `True` if tier == L2
- `customer_name` / `primary_account_id` — convenience accessors
- `to_dossier()` — sanitized snapshot for escalation

## SessionAuthRegistry

Thread-safe in-memory registry (`threading.RLock`).

### Methods

| Method | Description |
|--------|-------------|
| `get_or_create_session_auth(session_id)` | Retrieve or create L0 session |
| `get_session_auth(session_id)` | Retrieve snapshot copy or `None` |
| `elevate_to_l1(session_id, customer)` | L0 → L1, requires valid `CustomerRecord` |
| `elevate_to_l2(session_id)` | L1 → L2, requires L1 + bound customer |
| `reset_session_auth(session_id)` | Reset to L0, clear context |
| `set_pending_transfer(session_id, data)` | Stage transfer parameters |
| `clear_pending_transfer(session_id)` | Clear staged transfer |
| `remove_session(session_id)` | Remove on call disconnect |
| `reset_all()` | Clear all sessions (test teardown) |

## Tier Transitions (Invariants)

1. `L0 → L1`: requires valid `CustomerRecord`; populates `authenticated_at`
2. `L1 → L2`: requires existing L1 session with bound customer; populates `otp_verified_at`
3. `L0 → L2`: **raises `InvalidTierTransitionError`**
4. Tier only increases; never decreases except via `reset_session_auth`

## Exceptions

- `AuthTierError` — base exception
- `InsufficientAuthTierError` — session tier below required tier
- `SessionNotFoundError` — session ID not in registry
- `InvalidTierTransitionError` — illegal state transition

## Decorators

| Decorator | Required Tier |
|-----------|---------------|
| `@require_l1()` | L1_IDENTIFIED |
| `@require_l2()` | L2_OTP_VERIFIED |
| `@enforce_tier(AuthTier.L2)` | Configurable tier |

Supports both sync and async functions; extracts `session_id` from kwargs, positional args, or objects/dicts containing `session_id`.

## Usage Example

```python
from src.shared.auth_state import (
    get_or_create_session_auth,
    elevate_to_l1,
    elevate_to_l2,
    require_tier,
    AuthTier,
)

session = get_or_create_session_auth("call-123")
session = elevate_to_l1("call-123", customer_record)
session = elevate_to_l2("call-123")

require_tier("call-123", AuthTier.L2_OTP_VERIFIED, action_name="transfer_funds")
```
