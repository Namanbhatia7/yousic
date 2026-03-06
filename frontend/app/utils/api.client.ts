export type ApiClientOptions = {
  baseUrl: string;
  getIdToken: () => string | null;
};

export class ApiClient {
  private baseUrl: string;
  private getIdToken: () => string | null;

  constructor(opts: ApiClientOptions) {
    this.baseUrl = opts.baseUrl.replace(/\/$/, "");
    this.getIdToken = opts.getIdToken;
  }

  private headers(): HeadersInit {
    const token = this.getIdToken();
    return token ? { Authorization: `Bearer ${token}` } : {};
  }

  async getJson<T>(path: string): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, { headers: this.headers() });
    if (!res.ok) throw new Error(await res.text());
    return (await res.json()) as T;
  }

  async postJson<T>(path: string, body: unknown): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...this.headers() },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(await res.text());
    return (await res.json()) as T;
  }
}

