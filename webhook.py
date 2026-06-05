import hmac, subprocess, os
from fastapi import FastAPI, Request, HTTPException
import uvicorn

app = FastAPI()
SECRET = os.environ.get("WEBHOOK_SECRET", "change-me")
REPO_DIR = "/var/www/xz-ai"

@app.api_route("/{path:path}", methods=["GET", "POST", "HEAD"])
async def hook(request: Request, path: str):
    event = request.headers.get("X-GitHub-Event", "")

    if event == "ping":
        return {"msg": "pong"}

    body = await request.body()
    sig = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(SECRET.encode(), body, "sha256").hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(403, "invalid signature")

    if event == "push":
        payload = await request.json()
        if payload.get("ref") == "refs/heads/main":
            subprocess.run(["git", "stash"], cwd=REPO_DIR)
            subprocess.run(["git", "pull"], cwd=REPO_DIR)
            subprocess.run(["git", "stash", "pop"], cwd=REPO_DIR)
            subprocess.run(["sudo", "systemctl", "restart", "xz-ai"])

    return {"ok": True}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8766)
