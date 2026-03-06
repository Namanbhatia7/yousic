import { initializeApp, type FirebaseApp } from "firebase/app";
import {
  getAuth,
  type Auth,
  onIdTokenChanged,
  type User,
} from "firebase/auth";

let _app: FirebaseApp | undefined;
let _auth: Auth | undefined;

export function getFirebaseApp(): FirebaseApp {
  if (_app) return _app;

  const config = {
    apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
    authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
    projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
    storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET,
    messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID,
    appId: import.meta.env.VITE_FIREBASE_APP_ID,
  };

  _app = initializeApp(config);
  return _app;
}

export function getFirebaseAuth(): Auth {
  if (_auth) return _auth;
  _auth = getAuth(getFirebaseApp());
  return _auth;
}

export type AuthState = {
  user: User | null;
  idToken: string | null;
};

export function subscribeAuthState(cb: (s: AuthState) => void): () => void {
  const auth = getFirebaseAuth();
  return onIdTokenChanged(auth, async (user) => {
    const idToken = user ? await user.getIdToken() : null;
    cb({ user, idToken });
  });
}

