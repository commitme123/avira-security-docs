# Health Checks & Models

Files: `src/shared/health.py`, `src/shared/models.py`

## Endpoints

`health_router` provides:

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/health` | GET | No | Basic health: service, version, environment |
| `/ready` | GET | No | Readiness: dependencies status |
| `/live` | GET | No | Kubernetes liveness: `200 OK` |
| `/ping` | GET | No | Simple ping: `{"pong": true, "service": "..."}` |

## Usage

```python
from fastapi import FastAPI
from src.shared.health import health_router, set_service_name

app = FastAPI(title="AVIRA RAG Service")
set_service_name("rag-service")
app.include_router(health_router)
```

Service names are auto-detected from `request.app.title` via `_SERVICE_MAP`, or set manually with `set_service_name()`.

## Shared Pydantic Models

| Model | Fields |
|-------|--------|
| `HealthResponse` | `status`, `service`, `version`, `environment`, `timestamp` |
| `ReadinessResponse` | `status`, `service`, `dependencies`, `timestamp` |
| `ErrorResponse` | `detail`, `status_code`, `service`, `timestamp` |
| `SuccessResponse` | `status`, `message`, `data`, `service`, `timestamp` |
| `PaginationParams` | `page` (>=1), `page_size` (1-100) |
| `PaginatedResponse` | `items`, `total`, `page`, `page_size`, `total_pages` |

## Utilities

- `utc_timestamp()` — current UTC ISO 8601 string
- `set_service_name(name)` — override service name for health responses
