# Rate Limiting

File: `src/shared/rate_limit.py`

## Overview

Redis-backed sliding window rate limiter implemented as a FastAPI decorator.

## Decorator Signature

```python
@rate_limit(limit=100, window=60, per_ip=False)
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `limit` | `100` | Max requests allowed in window |
| `window` | `60` | Time window in seconds |
| `per_ip` | `False` | If `True`, limit by client IP; otherwise by Bearer token |

## Identifier Selection

- `per_ip=True`: uses `request.client.host`
- `per_ip=False`: uses the `Authorization: Bearer <token>` value (truncated to 20 chars), falls back to IP

## Behavior

| Condition | Result |
|-----------|--------|
| Redis unavailable | Fail-open: request proceeds |
| Request under limit | Increments counter, proceeds |
| Request over limit | `HTTP 429 Too Many Requests` with `Retry-After` header |
| No `Request` object found | Proceeds without limiting |

## Implementation Details

- Redis key format: `rate_limit:{func_name}:{identifier}`
- Uses `INCR` + `EXPIRE` in a pipeline for atomicity
- `TTL` is read for `Retry-After` header on limit exceeded

## Usage Example

```python
from fastapi import Request
from src.shared.rate_limit import rate_limit

@app.get("/endpoint")
@rate_limit(limit=100, window=60, per_ip=False)
async def endpoint(request: Request):
    return {"ok": True}
```

## Fail-Open Safety

If `redis_client` is `None` (connection failed at import) or a `redis.RedisError` occurs during verification, the decorated function executes without rate limiting. This prevents the security control from becoming a single point of failure that blocks legitimate traffic.
