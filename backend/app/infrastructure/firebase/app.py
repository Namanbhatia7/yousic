from __future__ import annotations

import os
from functools import lru_cache

import firebase_admin
from firebase_admin import credentials

from app.config import settings


@lru_cache(maxsize=1)
def get_firebase_app() -> firebase_admin.App:
    if firebase_admin._apps:
        return firebase_admin.get_app()

    cred = None
    if settings.google_application_credentials:
        cred = credentials.Certificate(settings.google_application_credentials)
    elif os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
        # Firebase Admin will pick this up implicitly too, but being explicit is clearer.
        cred = credentials.Certificate(os.getenv("GOOGLE_APPLICATION_CREDENTIALS"))  # type: ignore[arg-type]

    if cred is None:
        # For local development, allow initializing without explicit credentials
        # (e.g. when using emulators). Some operations will fail if not authorized.
        return firebase_admin.initialize_app(options={"projectId": settings.firebase_project_id} if settings.firebase_project_id else None)

    return firebase_admin.initialize_app(cred, options={"projectId": settings.firebase_project_id} if settings.firebase_project_id else None)

