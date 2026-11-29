# Ephemeral OTP Lifecycle

File: `src/shared/auth_state.py` (class `EphemeralOtpManager`)

## OTP Properties

- 4-digit numeric passcode (ASCII)
- 120-second TTL (configurable)
- Maximum 3 failed attempts
- Single-use: consumed and purged on successful verification
- Constant-time comparison via `hmac.compare_digest`

## EphemeralOtpRecord

| Field | Description |
|-------|-------------|
| `session_id` | Bound session identifier |
| `code` | Canonical 4-digit passcode |
| `created_at` | Creation epoch |
| `expires_at` | Expiration epoch |
| `attempts` | Failed attempt count |
| `max_attempts` | Limit before lockout (default 3) |
| `is_consumed` | Single-use flag |
| `phone_number` | Optional delivery number |

Properties: `is_expired`, `is_locked`, `is_valid`

## EphemeralOtpManager

### Methods

| Method | Description |
|--------|-------------|
| `generate_otp(session_id, ...)` | Create and store OTP |
| `verify_otp(session_id, candidate)` | Verify spoken/numeric passcode |
| `get_otp(session_id)` | Retrieve active record copy |
| `invalidate_otp(session_id)` | Purge OTP |
| `reset()` | Clear all records (test isolation) |

### Code Generation Priority

1. `deterministic_code` parameter (if provided)
2. `pinned_code` (default `"7519"` for testing/Scenario 01)
3. CSPRNG via `secrets.randbelow(10000)`

### Verification Flow

1. Check session exists and record is active
2. Check TTL (120s) — expired records are purged
3. Check lockout (max 3 attempts) — locked records are purged
4. Normalize candidate input via `normalize_spoken_otp`
5. Constant-time compare against stored code
6. On success: mark consumed, purge record, return success
7. On failure: increment attempts; if max reached, purge and lockout

## Verification Results

`OtpVerificationResult` contains:
- `success` (bool)
- `status` (`OtpStatus`: `ACTIVE`, `EXPIRED`, `MAX_ATTEMPTS_EXCEEDED`, `CONSUMED`, `INVALID`, `NOT_FOUND`)
- `message` (bilingual explanation)
- `remaining_attempts`
- `normalized_code` (on success)

## Usage Example

```python
from src.shared.auth_state import get_otp_manager

manager = get_otp_manager()
record = manager.generate_otp("call-123", phone_number="+974xxxxxxxx")
result = manager.verify_otp("call-123", "7519")
assert result.success is True
```
