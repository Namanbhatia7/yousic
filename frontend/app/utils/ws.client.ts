export type RoomWsMessage =
  | { type: "playback_state"; roomId: string; currentTrackId: string | null; isPlaying: boolean; positionMs: number; serverTimestampMs: number; queueIds: string[]; queueIndex: number }
  | { type: "error"; message: string }
  | { type: "pong"; serverTimestampMs: number };

export class RoomWebSocket {
  private ws: WebSocket;

  constructor(opts: { baseUrl: string; roomId: string; idToken: string }) {
    const httpBase = opts.baseUrl.replace(/\/$/, "");
    const wsBase = httpBase.startsWith("https://")
      ? httpBase.replace("https://", "wss://")
      : httpBase.replace("http://", "ws://");
    const url = `${wsBase}/ws/rooms/${encodeURIComponent(opts.roomId)}?token=${encodeURIComponent(opts.idToken)}`;
    this.ws = new WebSocket(url);
  }

  onMessage(cb: (msg: RoomWsMessage) => void) {
    this.ws.addEventListener("message", (e) => {
      try {
        cb(JSON.parse(String(e.data)));
      } catch {
        // ignore
      }
    });
  }

  send(msg: unknown) {
    this.ws.send(JSON.stringify(msg));
  }

  close() {
    this.ws.close();
  }
}

