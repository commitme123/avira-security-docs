"""Example: JWT Authentication & RBAC usage in a FastAPI app."""

from fastapi import FastAPI, Depends
from src.shared.security import get_current_user, require_admin, require_agent, security_manager

app = FastAPI()


@app.post("/auth/login")
async def login(username: str, password: str):
    """Demo login — replace with real DB lookup."""
    token = security_manager.create_access_token(user_id=username, role="user")
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me")
async def me(user: dict = Depends(get_current_user)):
    return {"user_id": user["sub"], "role": user["role"]}


@app.get("/admin")
async def admin_only(user: dict = Depends(require_admin)):
    return {"message": "admin access granted", "user": user["sub"]}


@app.get("/agent")
async def agent_only(user: dict = Depends(require_agent)):
    return {"message": "agent or admin access", "user": user["sub"]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
