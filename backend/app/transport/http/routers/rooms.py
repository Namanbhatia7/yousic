from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.application.use_cases import RoomsUseCases
from app.infrastructure.firebase.auth import CurrentUser
from app.deps import get_current_user, get_rooms_use_cases
from app.transport.http.schemas import RoomCreateRequest, RoomJoinRequest, RoomResponse


router = APIRouter(prefix="/api/rooms", tags=["rooms"])


@router.post("", response_model=RoomResponse)
def create_room(
    body: RoomCreateRequest,
    user: CurrentUser = Depends(get_current_user),
    uc: RoomsUseCases = Depends(get_rooms_use_cases),
):
    result = uc.create_room(owner_uid=user.uid, name=body.name)
    r = result.room
    return RoomResponse(id=r.id, code=r.code, ownerUid=r.owner_uid, name=r.name, isActive=r.is_active)


@router.post("/join", response_model=RoomResponse)
def join_room(
    body: RoomJoinRequest,
    user: CurrentUser = Depends(get_current_user),
    uc: RoomsUseCases = Depends(get_rooms_use_cases),
):
    try:
        room = uc.join_room(room_code=body.code.upper(), user_uid=user.uid)
    except ValueError as e:
        if str(e) == "room_not_found":
            raise HTTPException(status_code=404, detail="room_not_found")
        raise
    return RoomResponse(id=room.id, code=room.code, ownerUid=room.owner_uid, name=room.name, isActive=room.is_active)

