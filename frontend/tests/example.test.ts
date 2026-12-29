import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, ApiRequestError } from "../src/lib/api-client";

const reply = (status: number, body?: unknown) =>
  vi.stubGlobal("fetch", vi.fn(async () => new Response(body === undefined ? null : JSON.stringify(body), { status })));
const call = () => vi.mocked(fetch).mock.calls[0] as [string, RequestInit];

describe("api client", () => {
  beforeEach(() => {
    const store = new Map<string, string>();
    vi.stubGlobal("window", {});
    vi.stubGlobal("localStorage", {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => store.set(k, v),
      removeItem: (k: string) => store.delete(k),
    });
  });
  afterEach(() => vi.unstubAllGlobals());

  it("sends the login token until it is cleared", async () => {
    api.setAuthToken("abc");
    reply(200, {});
    await api.get("/users/me");
    expect(call()[1].headers).toMatchObject({ Authorization: "Bearer abc" });

    api.clearAuthToken();
    reply(200, {});
    await api.get("/users/me");
    expect(call()[1].headers).not.toHaveProperty("Authorization");
  });

  it("encodes query values and leaves out missing ones", async () => {
    reply(200, {});
    await api.get("/search", { q: "a&b=c", page: 2, type: undefined });
    expect(call()[0]).toMatch(/\/search\?q=a%26b%3Dc&page=2$/);
  });

  it("passes on the message and status of an error", async () => {
    reply(403, { error: { code: "forbidden", message: "No access" } });
    const error = await api.get("/x").catch((e) => e);
    expect(error).toBeInstanceOf(ApiRequestError);
    expect(error).toMatchObject({ status: 403, code: "forbidden", message: "No access" });
  });

  it("copes with an error page that is not JSON", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>", { status: 502 })));
    await expect(api.get("/x")).rejects.toMatchObject({ status: 502 });
  });

  it("returns nothing for an empty reply", async () => {
    reply(204);
    expect(await api.delete("/x")).toBeUndefined();
  });
});
