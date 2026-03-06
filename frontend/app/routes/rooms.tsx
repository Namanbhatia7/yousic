import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router";
import { signOut } from "firebase/auth";

import { ApiClient } from "../utils/api.client";
import { getFirebaseAuth, subscribeAuthState } from "../utils/firebase.client";

type Room = { id: string; code: string; name: string };

export default function RoomsRoute() {
  const navigate = useNavigate();
  const auth = useMemo(() => getFirebaseAuth(), []);
  const [idToken, setIdToken] = useState<string | null>(null);
  const api = useMemo(
    () =>
      new ApiClient({
        baseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000",
        getIdToken: () => idToken,
      }),
    [idToken]
  );

  const [createName, setCreateName] = useState("My room");
  const [joinCode, setJoinCode] = useState("");
  const [lastRoom, setLastRoom] = useState<Room | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    return subscribeAuthState((s) => {
      if (!s.user) navigate("/login");
      setIdToken(s.idToken);
    });
  }, [navigate]);

  return (
    <div style={{ maxWidth: 720, margin: "48px auto", padding: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between" }}>
        <h1 style={{ fontSize: 28, fontWeight: 700 }}>Rooms</h1>
        <button
          onClick={async () => {
            await signOut(auth);
            navigate("/login");
          }}
        >
          Sign out
        </button>
      </div>

      <p style={{ opacity: 0.8 }}>
        Create a room or join by code. (For now we show only the last room you
        created/joined.)
      </p>

      <div style={{ display: "grid", gap: 16, marginTop: 16 }}>
        <section style={{ border: "1px solid #ddd", padding: 16 }}>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Create room</h2>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              setErr(null);
              try {
                const r = await api.postJson<any>("/api/rooms", {
                  name: createName,
                });
                setLastRoom({ id: r.id, code: r.code, name: r.name });
              } catch (e2: any) {
                setErr(e2?.message ?? "Create failed");
              }
            }}
            style={{ display: "flex", gap: 8, marginTop: 10 }}
          >
            <input value={createName} onChange={(e) => setCreateName(e.target.value)} />
            <button type="submit">Create</button>
          </form>
        </section>

        <section style={{ border: "1px solid #ddd", padding: 16 }}>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>Join room</h2>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              setErr(null);
              try {
                const r = await api.postJson<any>("/api/rooms/join", {
                  code: joinCode,
                });
                setLastRoom({ id: r.id, code: r.code, name: r.name });
              } catch (e2: any) {
                setErr(e2?.message ?? "Join failed");
              }
            }}
            style={{ display: "flex", gap: 8, marginTop: 10 }}
          >
            <input value={joinCode} onChange={(e) => setJoinCode(e.target.value)} placeholder="ROOMCODE" />
            <button type="submit">Join</button>
          </form>
        </section>

        {err ? <pre style={{ color: "crimson", whiteSpace: "pre-wrap" }}>{err}</pre> : null}

        {lastRoom ? (
          <section style={{ border: "1px solid #ddd", padding: 16 }}>
            <h2 style={{ fontSize: 18, fontWeight: 600 }}>Last room</h2>
            <div>
              <div>
                <b>Name:</b> {lastRoom.name}
              </div>
              <div>
                <b>Code:</b> {lastRoom.code}
              </div>
              <div style={{ marginTop: 8 }}>
                <Link to={`/rooms/${lastRoom.id}`}>Open room</Link>
              </div>
            </div>
          </section>
        ) : null}
      </div>
    </div>
  );
}

