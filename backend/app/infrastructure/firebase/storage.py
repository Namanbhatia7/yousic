from __future__ import annotations

from firebase_admin import storage

from app.infrastructure.firebase.app import get_firebase_app


class StorageService:
    def __init__(self, *, bucket_name: str | None = None) -> None:
        self._app = get_firebase_app()
        self._bucket = storage.bucket(name=bucket_name, app=self._app) if bucket_name else storage.bucket(app=self._app)

    def signed_url(self, *, storage_path: str, expires_seconds: int = 3600) -> str:
        blob = self._bucket.blob(storage_path)
        return blob.generate_signed_url(expiration=expires_seconds, method="GET")

