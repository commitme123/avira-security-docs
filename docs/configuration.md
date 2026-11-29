# Configuration Reference

All AVIRA services use a centralized Pydantic `Settings` class defined in `src/shared/config.py`.

## Key Fields

| Field | Default | Description |
|-------|---------|-------------|
| `ENVIRONMENT` | `"development"` | Execution tier: `development`, `staging`, `production`, `test` |
| `LOG_LEVEL` | `"INFO"` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) |
| `BANK_NAME` | `"QNB"` | Bank brand name |
| `AGENT_NAME` | `"Avira"` | Agent persona name |
| `DATABASE_URL` | `""` | PostgreSQL connection URL |
| `REDIS_URL` | `""` | Redis connection URL for rate limiting and session cache |
| `JWT_SECRET` | `"dev-secret-change-in-production"` | JWT signing secret |
| `JWT_ALGORITHM` | `"HS256"` | JWT signing algorithm |
| `JWT_EXPIRY_MINUTES` | `60` | Token expiry in minutes |
| `AUTH_DISABLED` | `False` | Bypass authentication (local dev only) |
| `REJECTION_THRESHOLD` | `0.65` | Complexity router confidence threshold |
| `LLM_MODEL` | `"gemini-2.0-flash"` | Default LLM model |
| `LLM_TIMEOUT_MS` | `15000` | LLM latency budget in ms |
| `GEMINI_API_KEY` | `None` | Google/Gemini API key |
| `SUPABASE_URL` / `SUPABASE_KEY` | `None` | Supabase credentials |

## Validators

- `LOG_LEVEL` must be a valid Python logging level.
- Brand identity fields (`BANK_NAME`, `AGENT_NAME`, etc.) must not be empty.
- `JWT_EXPIRY_MINUTES` must be greater than 0.
- `REJECTION_THRESHOLD` must be between 0.0 and 1.0.

## Environment Variables

Settings are loaded from `.env` at the repository root (or `PATH(".env")`). Example:

```env
ENVIRONMENT=production
JWT_SECRET=replace-with-a-strong-random-secret
JWT_EXPIRY_MINUTES=30
REDIS_URL=redis://localhost:6379
DATABASE_URL=postgresql://user:pass@host:5432/db
AUTH_DISABLED=False
```

> **Warning:** Never commit real secrets to version control. Use environment variables or a secrets manager in production.
