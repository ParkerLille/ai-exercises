from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.errors import register_error_handlers


app = FastAPI(title="AI Exercises API")
register_error_handlers(app)
app.include_router(api_router, prefix="/api/v1")
