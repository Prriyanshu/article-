import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routes.upload import (
    router as upload_router,
)

from backend.routes.documents import (
    router as documents_router,
)

from backend.routes.articles import (
    router as articles_router,
)

from backend.core.settings import (
    DOCUMENTS_DIR,
)


# ============================================================
# APPLICATION
# ============================================================

app = FastAPI(
    title="Newspaper Boundary Detector API",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

# Local development defaults.
#
# For deployment, set:
#
# CORS_ORIGINS=https://your-frontend-domain.com
#
# Multiple origins can be separated by commas:
#
# CORS_ORIGINS=https://site1.com,https://site2.com
#

cors_origins = os.getenv(
    "CORS_ORIGINS",
    (
        "http://localhost:5173,"
        "http://localhost:5174,"
        "http://127.0.0.1:5173,"
        "http://127.0.0.1:5174"
    ),
).split(",")


cors_origins = [
    origin.strip()
    for origin in cors_origins
    if origin.strip()
]


app.add_middleware(
    CORSMiddleware,

    allow_origins=cors_origins,

    allow_credentials=True,

    allow_methods=[
        "*"
    ],

    allow_headers=[
        "*"
    ],
)


# ============================================================
# API ROUTES
# ============================================================

app.include_router(
    upload_router
)


app.include_router(
    documents_router
)


app.include_router(
    articles_router
)


# ============================================================
# EXISTING DOCUMENT FILES
#
# Used by the newspaper page/boundary viewer.
#
# DO NOT REMOVE.
# ============================================================

app.mount(
    "/documents",

    StaticFiles(
        directory=str(
            DOCUMENTS_DIR
        )
    ),

    name="documents",
)


# ============================================================
# ARTICLE IMAGES / CROPS
#
# URLs:
#
#     /output/...
#
# Example:
#
#     /output/documents/doc_000007/...
#
# ============================================================

OUTPUT_DIR = Path(
    "output"
)


OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


app.mount(
    "/output",

    StaticFiles(
        directory=str(
            OUTPUT_DIR
        )
    ),

    name="output",
)


# ============================================================
# HOME / HEALTH CHECK
# ============================================================

@app.get("/")
def home():

    return {
        "message":
            "Newspaper Boundary Detector API Running"
    }