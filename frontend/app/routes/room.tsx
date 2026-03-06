import { useEffect, useMemo, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { ApiClient } from "../utils/api.client";
import { subscribeAuthState } from "../utils/firebase.client";
import { RoomWebSocket, type RoomWsMessage } from "../utils/ws.client";

type Track = {
  id: string;
  title: string;
  artist: string;
  durationMs: number;
  audioUrl?: string | null;
  storagePath?: string | null;
};

type PlaybackState = {
  roomId: string;
  currentTrackId: string | null;
  isPlaying: boolean;
  positionMs: number;
  serverTimestampMs: number;
};

const DRIFT_SEEK_THRESHOLD_MS = 180;

export default function RoomRoute() {
  const { roomId } = useParams();
  const navigate = useNavigate();
  const [idToken, setIdToken] = useState<string | null>(null);
  const api = useMemo(
    () =>
      new ApiClient({
        baseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
        getIdToken: () => idToken,
      }),
    [idToken]
  );

  const [tracks, setTracks] = useState<Track[]>([]);
  const [state, setState] = useState<PlaybackState | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const audioRef = useRef<HTMLAudioElement | null>(null);
  const wsRef = useRef<RoomWebSocket | null>(null);

  useEffect(() => {
    return subscribeAuthState((s) => {
      if (!s.user) navigate("/login");
      setIdToken(s.idToken);
    });
  }, [navigate]);

  useEffect(() => {
    if (!idToken || !roomId) return;
    setErr(null);

    let cancelled = false;

    (async () => {
      try {
        const t = await api.getJson<Track[]>("/api/tracks");
        if (!cancelled) setTracks(t);
      } catch (e2: any) {
        if (!cancelled) setErr(e2?.message ?? "Failed to load tracks");
      }
    })();

    const ws = new RoomWebSocket({
      baseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
      roomId,
      idToken,
    });
    wsRef.current = ws;
    ws.onMessage((msg: RoomWsMessage) => {
      if (msg.type === "playback_state") {
        setState({
          roomId: msg.roomId,
          currentTrackId: msg.currentTrackId,
          isPlaying: msg.isPlaying,
          positionMs: msg.positionMs,
          serverTimestampMs: msg.serverTimestampMs,
        });
      } else if (msg.type === "error") {
        setErr(msg.message);
      }
    });

    return () => {
      cancelled = true;
      ws.close();
      wsRef.current = null;
    };
  }, [api, idToken, roomId]);

  // Apply server state to local audio element (tight-ish sync).
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !state) return;

    const track = tracks.find((t) => t.id === state.currentTrackId) || null;
    const src = track?.audioUrl ?? null;
    if (src && audio.src !== src) {
      audio.src = src;
    }

    const targetSec = state.positionMs / 1000;
    const currentSec = audio.currentTime || 0;
    const driftMs = Math.round((currentSec - targetSec) * 1000);

    if (Math.abs(driftMs) > DRIFT_SEEK_THRESHOLD_MS) {
      try {
        audio.currentTime = targetSec;
      } catch {
        // ignore
      }
    }

    if (state.isPlaying) {
      audio.play().catch(() => {});
    } else {
      audio.pause();
    }
  }, [state, tracks]);

  const send = (msg: unknown) => wsRef.current?.send(msg);

  return (
    <div style={{ maxWidth: 900, margin: "48px auto", padding: 16 }}>
      <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
        <Link to="/rooms">← Rooms</Link>
        <h1 style={{ fontSize: 26, fontWeight: 700, margin: 0 }}>Room</h1>
        <div style={{ opacity: 0.7 }}>{roomId}</div>
      </div>

      {err ? <pre style={{ color: "crimson", whiteSpace: "pre-wrap" }}>{err}</pre> : null}

      <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: 16, marginTop: 16 }}>
        <section style={{ border: "1px solid #ddd", padding: 16 }}>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Player</h2>

          <audio ref={audioRef} controls style={{ width: "100%", marginTop: 8 }} />

          <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
            <button onClick={() => send({ type: "play" })}>Play</button>
            <button onClick={() => send({ type: "pause" })}>Pause</button>
            <button
              onClick={() => {
                const a = audioRef.current;
                if (!a) return;
                send({ type: "seek", positionMs: Math.floor(a.currentTime * 1000) });
              }}
            >
              Sync seek to my position
            </button>
          </div>

          <div style={{ marginTop: 12, fontFamily: "monospace", fontSize: 12, opacity: 0.85 }}>
            {state ? (
              <>
                <div>currentTrackId: {String(state.currentTrackId)}</div>
                <div>isPlaying: {String(state.isPlaying)}</div>
                <div>positionMs: {state.positionMs}</div>
                <div>serverTimestampMs: {state.serverTimestampMs}</div>
              </>
            ) : (
              <div>Waiting for sync...</div>
            )}
          </div>
        </section>

        <section style={{ border: "1px solid #ddd", padding: 16 }}>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Catalog</h2>
          <div style={{ display: "grid", gap: 10, marginTop: 10 }}>
            {tracks.length ? (
              tracks.map((t) => (
                <button
                  key={t.id}
                  onClick={() => send({ type: "set_track", trackId: t.id })}
                  style={{
                    textAlign: "left",
                    padding: 10,
                    border: "1px solid #eee",
                    background: t.id === state?.currentTrackId ? "#f5f5f5" : "white",
                    cursor: "pointer",
                  }}
                >
                  <div style={{ fontWeight: 600 }}>{t.title}</div>
                  <div style={{ opacity: 0.75, fontSize: 12 }}>{t.artist}</div>
                </button>
              ))
            ) : (
              <div style={{ opacity: 0.7 }}>
                No tracks yet. Add documents in Firestore collection <code>tracks</code>{" "}
                with fields <code>title</code>, <code>artist</code>, <code>durationMs</code>,{" "}
                and <code>audioUrl</code>.
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}

