// Chata relay (6.156, Petr: „obejít ntfy“): Flip a web se připojí přes WebSocket do jedné „místnosti“ (Durable Object).
// Flip → web: stav světel, zásuvek, živé hodnoty (poslední stav se pamatuje – web ho dostane hned po připojení).
// Web → Flip: povely pro světla. Flip dostává {"watch": počet otevřených webů} – živé hodnoty posílá jen, když se někdo dívá.
// Vstup jen se správným klíčem (KEY = tajemství Workeru, odvozené z hesla dat hlídače).
import { DurableObject } from "cloudflare:workers";

export class Room extends DurableObject {
  async fetch(req) {
    const role = new URL(req.url).searchParams.get("role") === "flip" ? "flip" : "web";
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server, [role]);
    if (role === "flip") {
      for (const old of this.ctx.getWebSockets("flip")) if (old !== server) try { old.close(1000, "nové spojení"); } catch (_) {}
      server.send(JSON.stringify({ watch: this.ctx.getWebSockets("web").length }));
    } else {
      const last = await this.ctx.storage.get("last");
      if (last) server.send(last);
      server.send(JSON.stringify({ relay: 1, flip: this.ctx.getWebSockets("flip").length > 0 }));
      this.watch();
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  async webSocketMessage(ws, msg) {
    if (typeof msg !== "string" || msg.length > 30000) return;
    if (msg === "ping") { try { ws.send("pong"); } catch (_) {} return; }
    const role = this.ctx.getTags(ws)[0];
    if (role === "flip") {
      if (msg.includes('"lt"')) await this.ctx.storage.put("last", msg);
      for (const w of this.ctx.getWebSockets("web")) try { w.send(msg); } catch (_) {}
    } else {
      const flips = this.ctx.getWebSockets("flip");
      for (const f of flips) try { f.send(msg); } catch (_) {}
      if (!flips.length) try { ws.send(JSON.stringify({ relay: 1, flip: false })); } catch (_) {}
    }
  }

  async webSocketClose(ws) {
    try { ws.close(); } catch (_) {}
    const role = this.ctx.getTags(ws)[0];
    if (role === "web") this.watch(ws);
    else for (const w of this.ctx.getWebSockets("web")) try { w.send(JSON.stringify({ relay: 1, flip: this.ctx.getWebSockets("flip").some(f => f !== ws) })); } catch (_) {}
  }

  async webSocketError(ws) { return this.webSocketClose(ws); }

  watch(gone) {
    const n = this.ctx.getWebSockets("web").filter(w => w !== gone).length;
    for (const f of this.ctx.getWebSockets("flip")) try { f.send(JSON.stringify({ watch: n })); } catch (_) {}
  }
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname !== "/ws") return new Response("chata relay ok");
    if (!env.KEY || url.searchParams.get("k") !== env.KEY) return new Response("forbidden", { status: 403 });
    if (req.headers.get("Upgrade") !== "websocket") return new Response("websocket only", { status: 426 });
    return env.ROOM.get(env.ROOM.idFromName("chata")).fetch(req);
  },
};
