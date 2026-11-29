# Auth Endpoints

File: `src/shared/auth_endpoints.py`

## Router

`auth_router` (prefix: `/auth`, tag: `authentication`)

## Endpoints

### `POST /auth/login`

Request body:

```json
{
  "username": "admin",
  "password": "admin123"
}
```

Response (`TokenResponse`):

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600,
  "role": "admin"
}
```

Demo credentials:

| Username | Password | Role |
|----------|----------|------|
| `admin` | `admin123` | `admin` |
| `agent` | `agent123` | `agent` |
| `user` | `user123` | `user` |

Invalid credentials return `401 Unauthorized`.

### `GET /auth/me`

Requires valid JWT via `get_current_user`.

Response:

```json
{
  "user_id": "admin",
  "role": "admin"
}
```

## Usage

```python
from fastapi import FastAPI
from src.shared.auth_endpoints import auth_router

app = FastAPI()
app.include_router(auth_router)
```
