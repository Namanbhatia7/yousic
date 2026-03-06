from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException, Request
from firebase_admin import auth as fb_auth

from app.infrastructure.firebase.app import get_firebase_app


@dataclass(frozen=True)
class CurrentUser:
    uid: str
    email: str | None


class FirebaseAuthVerifier:
    def __init__(self) -> None:
        get_firebase_app()

    def verify_token(self, token: str) -> CurrentUser:
        try:
            decoded = fb_auth.verify_id_token(token)
        except Exception:
            raise HTTPException(status_code=401, detail="invalid_token")
        return CurrentUser(uid=decoded["uid"], email=decoded.get("email"))

    def verify_request(self, request: Request) -> CurrentUser:
        authz = request.headers.get("authorization") or request.headers.get("Authorization")
        if not authz or not authz.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="missing_bearer_token")
        token = authz.split(" ", 1)[1].strip()
        return self.verify_token(token)

