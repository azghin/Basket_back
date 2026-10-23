from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models
# import schemas
from database import engine

# keep create_all or migrate with Alembic in future
models.Base.metadata.create_all(bind=engine)

from routers.teams import router as teams_router
from routers.players import router as players_router
from routers.venues import router as venues_router
from routers.games import router as games_router
from routers.events import router as events_router
from routers.playerStat import router as player_stats_router
# from routers.auth import router as auth_router

app = FastAPI(title="Sports Management API")

# CORS configuration - allow frontend to make requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins like ["http://localhost:3000"] allow_origins=["http://localhost:3000", "https://your-frontend-domain.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(teams_router)
app.include_router(players_router)
app.include_router(player_stats_router)
app.include_router(games_router)
app.include_router(venues_router)
app.include_router(events_router)
# app.include_router(auth_router)