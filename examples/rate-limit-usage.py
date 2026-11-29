"""Example: Rate limiting usage in a FastAPI app."""

from fastapi import FastAPI, Request
from src.shared.rate_limit import rate_limit

app = FastAPI()


@app.get("/public")
@rate_limit(limit=100, window=60, per_ip=True)
async def public_endpoint(request: Request):
    """Limited by IP address."""
    return {"ok": True}


@app.get("/user-action")
@rate_limit(limit=30, window=60, per_ip=False)
async def user_action(request: Request):
    """Limited by Bearer token (user identity)."""
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
