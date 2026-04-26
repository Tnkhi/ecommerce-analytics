from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from app.api.routes import analytics
from pathlib import Path

app = FastAPI(
    title="E-Commerce Analytics",
    description="Dashboard analytique e-commerce — Pipeline ETL + Star Schema PostgreSQL",
    version="2.0.0"
)

app.include_router(analytics.router, prefix="/api/v1", tags=["Analytics"])

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    html = Path("app/templates/dashboard.html").read_text(encoding="utf-8")
    return HTMLResponse(content=html)
