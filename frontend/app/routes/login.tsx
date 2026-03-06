import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router";
import { signInWithEmailAndPassword } from "firebase/auth";

import { getFirebaseAuth, subscribeAuthState } from "../utils/firebase.client";

export default function LoginRoute() {
  const navigate = useNavigate();
  const auth = useMemo(() => getFirebaseAuth(), []);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    return subscribeAuthState((s) => {
      if (s.user) navigate("/rooms");
    });
  }, [navigate]);

  return (
    <div style={{ maxWidth: 420, margin: "48px auto", padding: 16 }}>
      <h1 style={{ fontSize: 28, fontWeight: 700 }}>Login</h1>
      <p style={{ opacity: 0.8 }}>
        Sign in with Firebase Auth, then create/join a room.
      </p>

      <form
        onSubmit={async (e) => {
          e.preventDefault();
          setErr(null);
          try {
            await signInWithEmailAndPassword(auth, email, password);
            navigate("/rooms");
          } catch (e2: any) {
            setErr(e2?.message ?? "Login failed");
          }
        }}
        style={{ display: "grid", gap: 12, marginTop: 16 }}
      >
        <label style={{ display: "grid", gap: 6 }}>
          <div>Email</div>
          <input value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label style={{ display: "grid", gap: 6 }}>
          <div>Password</div>
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            type="password"
          />
        </label>

        {err ? (
          <div style={{ color: "crimson", whiteSpace: "pre-wrap" }}>{err}</div>
        ) : null}

        <button type="submit">Sign in</button>
      </form>
    </div>
  );
}

