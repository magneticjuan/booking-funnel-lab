from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from funnel import PERIODS, ROOT, demo_report

Period = Literal["all", "2025-02", "2025-03", "2025-04"]
app = FastAPI(title="Booking Funnel Lab", docs_url="/api/docs", redoc_url=None)


@app.get("/api/funnel")
def funnel(period: Period = "all"):
    return demo_report(period)


@app.get("/data/{period}.json", include_in_schema=False)
def dashboard_data(period: str):
    if period not in PERIODS:
        raise HTTPException(status_code=404, detail="Unknown period")
    return demo_report(period)


app.mount("/", StaticFiles(directory=ROOT / "docs", html=True), name="dashboard")
