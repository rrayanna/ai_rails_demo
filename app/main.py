from fastapi import FastAPI
from app.api.endpoints import audit
import uvicorn

app = FastAPI(
    title="Vanguardian API",
    description="AI Compliance Assistant for Investment Materials",
    version="1.0.0"
)

app.include_router(audit.router, prefix="/api/v1", tags=["audit"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
