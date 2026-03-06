import { Link } from "react-router";

export default function Home() {
  return (
    <div style={{ maxWidth: 720, margin: "72px auto", padding: 16 }}>
      <h1 style={{ fontSize: 34, fontWeight: 800, margin: 0 }}>Yousic</h1>
      <p style={{ opacity: 0.8 }}>
        Room-based music playback sync (FastAPI + Firebase + “Remix-style” frontend).
      </p>

      <div style={{ marginTop: 18, display: "flex", gap: 12 }}>
        <Link to="/login">Login</Link>
        <Link to="/rooms">Rooms</Link>
      </div>

      <div style={{ marginTop: 20, opacity: 0.75, fontSize: 13 }}>
        You’ll need to set Firebase env vars in <code>frontend/.env</code> and
        run the backend on <code>http://localhost:8000</code>.
      </div>
    </div>
  );
}
