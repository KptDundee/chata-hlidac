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
      // 6.206: hlášení Raspberry a jeho záznamy světel (ntfy má denní limit zpráv) – web / hlídač je dostane hned po připojení
      const hb = await this.ctx.storage.get("pihb");
      if (hb) server.send(hb);
      const pie = await this.ctx.storage.get("pie");
      if (pie && pie.length) server.send(JSON.stringify({ pie }));
      const pig = await this.ctx.storage.get("pig");     // 6.224: Raspberry řídí výkon River (krok 3B)
      if (pig) server.send(pig);
      const pib = await this.ctx.storage.get("pib");
      if (pib) server.send(pib);
      const pkt = await this.ctx.storage.get("pkt");
      if (pkt && pkt.length) server.send('{"pkts":[' + pkt.map(x => x.slice(7, -1)).join(",") + "]}");
      server.send(JSON.stringify(this.st()));
      this.watch();
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  async webSocketMessage(ws, msg) {
    if (typeof msg !== "string" || msg.length > 30000) return;
    if (msg === "ping") { try { ws.send("pong"); } catch (_) {} return; }
    const role = this.ctx.getTags(ws)[0];
    if (role === "pi" && msg.startsWith('{"pkt"')) {      // 6.235: balík dat z Raspberry (krok 7a) – posledních 20
      const L = (await this.ctx.storage.get("pkt")) || [];
      L.push(msg); while (L.length > 20) L.shift();
      await this.ctx.storage.put("pkt", L);
      await this.ctx.storage.put("pkt_t", Date.now());   // 6.278: kdy naposledy přišel balík (hlídání ticha Raspberry)
      return;
    }
    if (role === "pi" && (msg.startsWith('{"pig"') || msg.startsWith('{"pib"'))) {
      await this.ctx.storage.put(msg.startsWith('{"pig"') ? "pig" : "pib", msg);   // 6.227: pib = Bluetooth Raspberry
      for (const w of this.ctx.getWebSockets("web")) try { w.send(msg); } catch (_) {}
      return;
    }
    if (role === "pi" && (msg.startsWith('{"pihb"') || msg.startsWith('{"pie"'))) {
      if (msg.startsWith('{"pihb"')) await this.ctx.storage.put("pihb", msg);
      else {
        let m = null; try { m = JSON.parse(msg).pie; } catch (_) {}
        if (typeof m === "string") {
          const L = (await this.ctx.storage.get("pie")) || [];
          L.push(m);
          await this.ctx.storage.put("pie", L.slice(-1000));   // 6.210: všechny činnosti Raspberry (graf), ~3 dny
        }
      }
      return;
    }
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
    // 6.233: Raspberry potřebuje vědět, jestli je Flip připojený (rychlá upozornění – dokud Flip běží, jen záloha)
    const fl = JSON.stringify({ fst: this.ctx.getWebSockets("flip").some(x => x !== gone) ? 1 : 0 });
    for (const w of this.ctx.getWebSockets("pi")) try { if (w !== gone) w.send(fl); } catch (_) {}
  }

  async webSocketError(ws) { return this.webSocketClose(ws); }

  // 6.278: jak dlouho Raspberry neposlalo balík (ms) – volá cron Workeru
  async quietMs() { return Date.now() - ((await this.ctx.storage.get("pkt_t")) || 0); }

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

  // 6.278 (Petr 6. 12.: Raspberry v noci došla baterie – hlídač pak běžel jen 1× za 3,5 h, protože ho spouští Raspberry a
  // rozvrh GitHubu je nespolehlivý): každých 10 min – když Raspberry přes 15 min neposlalo balík, spustí hlídač prostředník.
  // Hlídač pak pozná ticho Raspberry a pošle „🍓 Raspberry se neozývá“. Token GH_TOKEN = tajemství Workeru (z RELAY_GH_TOKEN).
  async scheduled(ev, env, ctx) {
    if (!env.GH_TOKEN) return;
    const q = await env.ROOM.get(env.ROOM.idFromName("chata")).quietMs();
    if (q < 15 * 60 * 1000) return;
    const r = await fetch("https://api.github.com/repos/KptDundee/chata-hlidac/actions/workflows/hlidac.yml/dispatches", {
      method: "POST",
      headers: { "Authorization": "Bearer " + env.GH_TOKEN, "Accept": "application/vnd.github+json",
                 "User-Agent": "chata-relay", "Content-Type": "application/json" },
      body: JSON.stringify({ ref: "main", inputs: { test: "false", wake: "false" } }),
    });
    console.log("Raspberry mlčí " + Math.round(q / 60000) + " min → spouštím hlídač: HTTP " + r.status);
  },
};
