from fastapi import FastAPI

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

app = FastAPI(title="Sports Management API")

app.include_router(teams_router)
app.include_router(players_router)
app.include_router(player_stats_router)
app.include_router(games_router)
app.include_router(venues_router)
app.include_router(events_router)