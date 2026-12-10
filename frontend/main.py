from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from frontend.custom import implementation
from frontend.custom.config import ORIGINS

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(implementation.router)


@app.get("/robots.txt", include_in_schema=False)
async def robots():
    return FileResponse(Path(__file__).parent / "robots.txt")
