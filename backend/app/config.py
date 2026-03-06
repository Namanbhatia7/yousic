from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="YOUSIC_", env_file=".env", extra="ignore")

    environment: str = "dev"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    firebase_project_id: str | None = None
    firebase_use_emulators: bool = False
    firebase_emulator_host: str = "localhost"
    firebase_auth_emulator_port: int = 9099
    firebase_firestore_emulator_port: int = 8080
    firebase_storage_emulator_port: int = 9199

    # If set, Firebase Admin will use this explicit service account file.
    google_application_credentials: str | None = None


settings = Settings()

