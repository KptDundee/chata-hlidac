package cz.petr.chatabrana;

import android.content.Context;
import android.os.SystemClock;

import org.json.JSONObject;

import java.util.concurrent.TimeUnit;

import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;
import okhttp3.WebSocket;
import okhttp3.WebSocketListener;

/**
 * 1.9.27 (Petr: „obejít ntfy“ – denní limit zpráv): trvalé spojení na prostředníka na Cloudflare (Worker chata-relay).
 * Adresu a klíč pošle hlídač (povel -fc „rl“). Flip → web: stav světel / zásuvek / živé hodnoty; web → Flip: povely.
 * Prostředník hlásí {"watch": počet otevřených webů} – živé hodnoty se posílají jen, když se někdo dívá.
 */
final class RelayLink {
    interface Handler { void command(String name, boolean on); void watch(boolean on); }

    private final Context ctx;
    private final Handler h;
    private final OkHttpClient http = new OkHttpClient.Builder()
            .pingInterval(55, TimeUnit.SECONDS)          // udrží spojení (pár bajtů) a pozná, když spadne
            .connectTimeout(20, TimeUnit.SECONDS).build();
    private volatile WebSocket ws;
    private volatile boolean open, run;
    private volatile int watchers;
    private Thread th;
    private long backoff = 5_000;

    RelayLink(Context c, Handler h) { this.ctx = c; this.h = h; }

    boolean isOpen() { return open; }
    boolean watching() { return open && watchers > 0; }

    /** Pošle zprávu webu přes prostředníka; false = spojení teď není (pak se použije záloha). */
    boolean send(String msg) {
        WebSocket w = ws;
        return open && w != null && w.send(msg);
    }

    void start() {
        if (th != null && th.isAlive()) return;
        run = true;
        th = new Thread(() -> {
            String cfgWas = "";
            while (run) {
                String cfg = Prefs.get(ctx).getString("relay", "");
                if (cfg.isEmpty() || !cfg.contains("|")) { SystemClock.sleep(60_000); continue; }
                if (open && cfg.equals(cfgWas)) { SystemClock.sleep(10_000); continue; }
                if (open) { try { ws.close(1000, "nová adresa"); } catch (Exception ignored) {} open = false; }
                cfgWas = cfg;
                connect(cfg);
                // počkat, než se spojí nebo spadne
                for (int i = 0; i < 30 && run && ws != null && !open; i++) SystemClock.sleep(1000);
                if (!open) { SystemClock.sleep(backoff); backoff = Math.min(backoff * 2, 300_000); }
                else backoff = 5_000;
            }
        }, "relay");
        th.setDaemon(true);
        th.start();
    }

    void stop() {
        run = false;
        WebSocket w = ws; ws = null; open = false;
        if (w != null) try { w.close(1000, "stop"); } catch (Exception ignored) {}
        if (th != null) th.interrupt();
    }

    private void connect(String cfg) {
        String u = cfg.substring(0, cfg.indexOf('|')), k = cfg.substring(cfg.indexOf('|') + 1);
        String url = u.replaceFirst("^http", "ws") + "/ws?role=flip&k=" + android.net.Uri.encode(k);
        ws = http.newWebSocket(new Request.Builder().url(url).build(), new WebSocketListener() {
            @Override public void onOpen(WebSocket w, Response r) {
                if (w != ws) return;
                open = true;
                Prefs.log(ctx, "Prostředník (Cloudflare): připojeno");
            }
            @Override public void onMessage(WebSocket w, String text) {
                if (w != ws || "pong".equals(text)) return;
                try {
                    JSONObject m = new JSONObject(text);
                    if (m.has("watch")) {
                        boolean was = watchers > 0;
                        watchers = m.optInt("watch");
                        if (!was && watchers > 0) h.watch(true);
                        else if (was && watchers == 0) h.watch(false);
                        return;
                    }
                    if (m.has("n")) {                       // povel z webu {"n":"(S1) pokoj…","on":true,"t":…}
                        if (System.currentTimeMillis() / 1000 - m.optLong("t", 0) > 120) return;
                        final String n = m.optString("n"); final boolean on = m.optBoolean("on");
                        new Thread(() -> h.command(n, on), "light-cmd").start();
                    }
                } catch (Exception ignored) {}
            }
            @Override public void onClosed(WebSocket w, int code, String reason) { if (w == ws) { open = false; watchers = 0; } }
            @Override public void onFailure(WebSocket w, Throwable t, Response r) {
                if (w != ws) return;
                if (open) Prefs.log(ctx, "Prostředník: spojení spadlo (" + t.getClass().getSimpleName() + ") – připojím znovu");
                else if (r != null && r.code() == 403) Prefs.log(ctx, "Prostředník: odmítl klíč (403)");
                open = false; watchers = 0;
            }
        });
    }
}
