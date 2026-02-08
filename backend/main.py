from fastapi import FastAPI, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from . import database, crawler
import os

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure database is initialized
@app.on_event("startup")
async def startup_event():
    await database.init_db()

# Models
class CrawlRequest(BaseModel):
    url: str
    duration: int # in seconds

# Endpoints
@app.post("/crawl")
async def start_crawl(request: CrawlRequest, background_tasks: BackgroundTasks):
    # Run crawl in background so UI doesn't freeze
    background_tasks.add_task(crawler.crawl, request.url, request.duration)
    return {"message": "Crawl started successfully", "duration": request.duration}

@app.get("/graph")
async def get_graph():
    data = await database.get_graph_data()
    if data['nodes']:
        print(f"DEBUG: Main return sample: {data['nodes'][0]}")
    return data

@app.delete("/reset")
async def reset_graph():
    await database.clear_db()
    return {"message": "Database cleared"}

# Mount frontend
# We assume frontend is in ../frontend relative to this file
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")
else:
    print(f"Warning: Frontend directory not found at {frontend_path}")
