// Chata relay (6.156, Petr: „obejít ntfy“): Flip a web se připojí přes WebSocket do jedné „místnosti“ (Durable Object).
// Flip → web: stav světel, zásuvek, živé hodnoty (poslední stav se pamatuje – web ho dostane hned po připojení).
// Web → Flip: povely pro světla. Flip dostává {"watch": počet otevřených webů} – živé hodnoty posílá jen, když se někdo dívá.
// 6.204 (Raspberry na chatě, krok 2): role „pi“ – povely z webu jdou Raspberry (když je připojené), jinak Flipu; stav od
// Raspberry jde webu stejně jako od Flipu. Web dostane {"relay":1, "flip": brána připojená, "pi": Raspberry připojené}.
// Vstup jen se správným klíčem (KEY = tajemství Workeru, odvozené z hesla dat hlídače).
import { DurableObject } from "cloudflare:workers";

export class Room extends DurableObject {
  async fetch(req) {
    const r0 = new URL(req.url).searchParams.get("role");
    const role = r0 === "flip" || r0 === "pi" ? r0 : "web";
    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    this.ctx.acceptWebSocket(server, [role]);
    if (role !== "web") {
      for (const old of this.ctx.getWebSockets(role)) if (old !== server) try { old.close(1000, "nové spojení"); } catch (_) {}
      server.send(JSON.stringify({ watch: this.ctx.getWebSockets("web").length }));
      this.status();
    } else {
      const last = await this.ctx.storage.get("last");
      if (last) server.send(last);
      server.send(JSON.stringify(this.st()));
      this.watch();
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  async webSocketMessage(ws, msg) {
    if (typeof msg !== "string" || msg.length > 30000) return;
    if (msg === "ping") { try { ws.send("pong"); } catch (_) {} return; }
    const role = this.ctx.getTags(ws)[0];
    if (role !== "web") {
      if (msg.includes('"lt"')) await this.ctx.storage.put("last", msg);
      for (const w of this.ctx.getWebSockets("web")) try { w.send(msg); } catch (_) {}
    } else {
      const pis = this.ctx.getWebSockets("pi");
      const to = pis.length ? pis : this.ctx.getWebSockets("flip");     // Raspberry má přednost
      for (const f of to) try { f.send(msg); } catch (_) {}
      if (!to.length) try { ws.send(JSON.stringify(this.st())); } catch (_) {}
    }
  }

  async webSocketClose(ws) {
    try { ws.close(); } catch (_) {}
    const role = this.ctx.getTags(ws)[0];
    if (role === "web") this.watch(ws);
    else this.status(ws);
  }

  st(gone) {
    const f = this.ctx.getWebSockets("flip").some(x => x !== gone), p = this.ctx.getWebSockets("pi").some(x => x !== gone);
    return { relay: 1, flip: f || p, pi: p };
  }

  status(gone) {
    const m = JSON.stringify(this.st(gone));
    for (const w of this.ctx.getWebSockets("web")) try { w.send(m); } catch (_) {}
  }

  async webSocketError(ws) { return this.webSocketClose(ws); }

  watch(gone) {
    const n = this.ctx.getWebSockets("web").filter(w => w !== gone).length;
    for (const f of [...this.ctx.getWebSockets("flip"), ...this.ctx.getWebSockets("pi")]) try { f.send(JSON.stringify({ watch: n })); } catch (_) {}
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
