# JWT Authentication & RBAC

File: `src/shared/security.py`

## Token Structure

JWTs are signed with `HS256` and contain:

```json
{
  "sub": "user_id",
  "role": "admin|agent|user",
  "exp": 1733000000,
  "iat": 1732996400,
  "iss": "avira"
}
```

## SecurityManager

`SecurityManager` handles token creation and verification:

- `create_access_token(user_id, role="user")` — signs and returns a JWT string
- `verify_token(token)` — decodes and validates the JWT, raises `HTTPException 401` on expiry or invalid signature

## FastAPI Dependencies

| Dependency | Behavior |
|------------|----------|
| `get_current_user` | Extracts and verifies the Bearer token; returns user dict |
| `require_admin` | Depends on `get_current_user`; raises `403` if role != `"admin"` |
| `require_agent` | Depends on `get_current_user`; raises `403` if role not in `("agent", "admin")` |
| `optional_auth` | Returns user dict or `None` if no valid token; never raises |

## Dev Bypass

When `settings.AUTH_DISABLED` is `True`:
- `create_access_token` returns `"dev-token"`
- `verify_token` returns `{"sub": "dev-user", "role": "admin"}`
- `get_current_user` returns `{"sub": "dev-user", "role": "admin"}`

> ⚠️ `AUTH_DISABLED` must be `False` in production.

## Usage Example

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

## Auth Endpoints (`auth_endpoints.py`)

- `POST /auth/login` — accepts `username`/`password`, returns JWT (`TokenResponse`)
- `GET /auth/me` — returns current `user_id` and `role`

Demo credentials:
- `admin` / `admin123` (role: admin)
- `agent` / `agent123` (role: agent)
- `user` / `user123` (role: user)
