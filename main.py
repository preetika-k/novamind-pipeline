"""NovaMind AI Marketing Pipeline — FastAPI app + CLI entry point."""

import asyncio
import json
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

import db
from analytics import get_campaign_report, get_optimization_report
from pipeline import run_pipeline, optimize_next

load_dotenv()

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("novamind")

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(application):
    db.init_db()
    db.seed_contacts()
    log.info("Database initialized and contacts seeded")
    yield


# FastAPI app
app = FastAPI(title="NovaMind Marketing Pipeline", version="1.0.0", lifespan=lifespan)


# --- Pydantic models ---

class PipelineRequest(BaseModel):
    topic: str


@app.get("/")
async def dashboard():
    return FileResponse(STATIC_DIR / "dashboard.html")


@app.post("/api/pipeline/run")
async def api_run_pipeline(req: PipelineRequest):
    try:
        result = await run_pipeline(req.topic)
        return JSONResponse(result)
    except Exception as e:
        log.exception("Pipeline failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/campaigns")
async def api_list_campaigns():
    campaigns = db.list_campaigns()
    return JSONResponse(campaigns)


@app.get("/api/campaigns/{campaign_id}")
async def api_get_campaign(campaign_id: int):
    report = get_campaign_report(campaign_id)
    if not report:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return JSONResponse(report)


@app.post("/api/optimize")
async def api_optimize():
    try:
        suggestions = await get_optimization_report()
        return JSONResponse({"suggestions": suggestions})
    except Exception as e:
        log.exception("Optimization failed")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/contacts")
async def api_list_contacts():
    contacts = db.list_contacts()
    return JSONResponse(contacts)


@app.get("/api/analytics")
async def api_all_analytics():
    analytics = db.get_all_analytics()
    return JSONResponse(analytics)


# --- CLI ---

def cli():
    if len(sys.argv) < 2:
        print(
            "Usage:\n"
            "  python main.py serve              Start the web server\n"
            "  python main.py run <topic>         Run the full pipeline\n"
            "  python main.py optimize            Get AI optimization suggestions\n"
            "  python main.py campaigns           List all campaigns\n"
            "  python main.py report <id>         Get campaign report"
        )
        sys.exit(1)

    command = sys.argv[1]

    if command == "serve":
        import uvicorn
        port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000
        uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

    elif command == "run":
        if len(sys.argv) < 3:
            print("Error: Please provide a topic. Example: python main.py run 'AI in creative automation'")
            sys.exit(1)
        topic = " ".join(sys.argv[2:])
        db.init_db()
        db.seed_contacts()
        result = asyncio.run(run_pipeline(topic))
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)
        print(f"Campaign ID: {result['campaign_id']}")
        print(f"Blog Title:  {result['blog_title']}")
        print(f"Outline:     {', '.join(result['blog_outline'])}")
        print(f"Newsletters: {result['newsletters_sent']} sent")
        print("\n--- Analytics ---")
        for a in result["analytics"]:
            print(f"  {a['persona']}: opens={a['open_rate']}%, clicks={a['click_rate']}%")
        print("\n--- AI Performance Summary ---")
        print(result["ai_summary"])

    elif command == "optimize":
        db.init_db()
        suggestions = asyncio.run(optimize_next())
        print("\n" + "=" * 60)
        print("AI OPTIMIZATION SUGGESTIONS")
        print("=" * 60)
        print(suggestions)

    elif command == "campaigns":
        db.init_db()
        campaigns = db.list_campaigns()
        if not campaigns:
            print("No campaigns found. Run a pipeline first.")
        else:
            for c in campaigns:
                print(f"  [{c['id']}] {c['blog_title']} ({c['status']}) - {c['created_at']}")

    elif command == "report":
        if len(sys.argv) < 3:
            print("Error: Please provide a campaign ID. Example: python main.py report 1")
            sys.exit(1)
        db.init_db()
        report = get_campaign_report(int(sys.argv[2]))
        if not report:
            print("Campaign not found.")
        else:
            print(json.dumps(report, indent=2, default=str))

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    cli()
