from __future__ import annotations

import time

from app.domain.entities import PlaybackState


class SyncService:
    """
    Canonical time model for tight-ish sync.

    We store (position_ms, is_playing, last_update_ts_ms). At any moment:
      expected_position = position_ms + (now - last_update_ts_ms) if playing.
    """

    def now_ms(self) -> int:
        return int(time.time() * 1000)

    def compute_expected_position_ms(self, state: PlaybackState, *, at_ts_ms: int | None = None) -> int:
        now = at_ts_ms if at_ts_ms is not None else self.now_ms()
        if not state.is_playing:
            return max(0, state.position_ms)
        return max(0, state.position_ms + (now - state.last_update_ts_ms))

    def snapshot_for_client(self, state: PlaybackState) -> dict:
        now = self.now_ms()
        return {
            "type": "playback_state",
            "roomId": state.room_id,
            "currentTrackId": state.current_track_id,
            "isPlaying": state.is_playing,
            "positionMs": self.compute_expected_position_ms(state, at_ts_ms=now),
            "lastUpdateTsMs": state.last_update_ts_ms,
            "serverTimestampMs": now,
            "queueIds": state.queue_ids,
            "queueIndex": state.queue_index,
        }

