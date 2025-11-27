from fastapi import FastAPI
from typing import List

import models
import schemas
from database import engine

# keep create_all or migrate with Alembic in future
models.Base.metadata.create_all(bind=engine)

from routers.teams import router as teams_router

app = FastAPI(title="Sports Management API")

app.include_router(teams_router)