import logging

import fastapi_swagger_dark as swagger_dark_theme
from fastapi import APIRouter, FastAPI

from app.api.v1.router import router as api_router_v1
from app.exceptions.handlers import register_exception_handlers
from app.web.router import router as web_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


app = FastAPI(title="Schedule API", version="1.0.0", docs_url=None)

# Swagger - dark theme
docs_router = APIRouter()
swagger_dark_theme.install(docs_router)
app.include_router(docs_router)

# Routes
app.include_router(web_router)
app.include_router(router=api_router_v1, prefix="/api/v1")

# Handlers
register_exception_handlers(app)
