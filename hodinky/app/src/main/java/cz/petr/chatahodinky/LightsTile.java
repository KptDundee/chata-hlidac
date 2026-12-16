package cz.petr.chatahodinky;

import android.content.Context;
import android.content.SharedPreferences;

import androidx.annotation.NonNull;
import androidx.concurrent.futures.CallbackToFutureAdapter;
import androidx.wear.protolayout.ActionBuilders;
import androidx.wear.protolayout.ColorBuilders;
import androidx.wear.protolayout.DimensionBuilders;
import androidx.wear.protolayout.LayoutElementBuilders;
import androidx.wear.protolayout.ModifiersBuilders;
import androidx.wear.protolayout.ResourceBuilders;
import androidx.wear.protolayout.TimelineBuilders;
import androidx.wear.tiles.RequestBuilders;
import androidx.wear.tiles.TileBuilders;
import androidx.wear.tiles.TileService;

import com.google.common.util.concurrent.ListenableFuture;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;

/** 1.16 (Petr: „samostatnou obrazovku jen se světly, ať se dá ťuknout“): dlaždice Světla – 4 velká tlačítka
 *  (Terasa, Ložnice, Pokoj, Chodba). Stav posílá Raspberry do ntfy <téma>-lt (při každé změně), ťuknutí pošle
 *  povel do <téma>-cmd {n: jméno světla, on, t}; Raspberry ho hned provede a pošle nový stav.
 *  Do potvrzení je tlačítko oranžově orámované „⏳“. */
public class LightsTile extends TileService {
    static final String[] KEYS = {"terasa", "loznice", "pokoj", "chodba"};
    static final String[] NAMES = {"Terasa", "Ložnice", "Pokoj", "Chodba"};
    private static final int GREY = 0xFFAAAAAA, WHITE = 0xFFFFFFFF, ON_BG = 0xFFFFD84A, OFF_BG = 0xFF2A3140, PEND = 0xFFFFA040;

    @NonNull
    @Override
    protected ListenableFuture<TileBuilders.Tile> onTileRequest(@NonNull RequestBuilders.TileRequest req) {
        return CallbackToFutureAdapter.getFuture(completer -> {
            String id = req.getCurrentState().getLastClickableId();
            if (id != null && id.startsWith("lt:")) tap(this, Integer.parseInt(id.substring(3)));
            completer.set(tile(this, req.getDeviceConfiguration().getScreenWidthDp()));
            background(this, false);
            return "chata-lights";
        });
    }

    @NonNull
    @Override
    protected ListenableFuture<ResourceBuilders.Resources> onTileResourcesRequest(@NonNull RequestBuilders.ResourcesRequest req) {
        return CallbackToFutureAdapter.getFuture(completer -> {
            completer.set(new ResourceBuilders.Resources.Builder().setVersion("1").build());
            return "chata-lights-res";
        });
    }

    static String norm(String s) {
        return Normalizer.normalize(s == null ? "" : s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase();
    }

    /** Uložený stav světel {t, lt: [{n, on}]} */
    static JSONObject cached(Context c) {
        try {
            String s = Data.prefs(c).getString("lt_json", null);
            return s == null ? null : new JSONObject(s);
        } catch (Exception e) {
            return null;
        }
    }

    /** Světlo k místnosti: {jméno, svítí (1/0)} nebo null, když takové světlo není. */
    static Object[] light(JSONObject d, int i) {
        if (d == null) return null;
        JSONArray a = d.optJSONArray("lt");
        if (a == null) return null;
        for (int k = 0; k < a.length(); k++) {
            JSONObject x = a.optJSONObject(k);
            if (x != null && norm(x.optString("n")).contains(KEYS[i])) return new Object[]{x.optString("n"), x.optInt("on", 0)};
        }
        return null;
    }

    /** Ťuknutí: zapamatovat čekající povel (hned se ukáže) a poslat ho na pozadí. */
    static void tap(Context c, int i) {
        if (i < 0 || i >= KEYS.length) return;
        Object[] L = light(cached(c), i);
        if (L == null) return;
        SharedPreferences p = Data.prefs(c);
        long now = System.currentTimeMillis();
        if (now - p.getLong("lt_tap_" + i, 0) < 2500) return;          // stejné ťuknutí doručené dvakrát
        boolean want = (int) L[1] == 0;
        if (p.getLong("lt_pend_t_" + i, 0) > now - 30_000) want = !p.getBoolean("lt_pend_on_" + i, want);   // druhé ťuknutí během čekání = zpět
        p.edit().putLong("lt_tap_" + i, now).putLong("lt_pend_t_" + i, now).putBoolean("lt_pend_on_" + i, want).apply();
        final boolean on = want;
        final String name = (String) L[0];
        final Context ac = c.getApplicationContext();
        new Thread(() -> {
            // 1.17: přes prostředníka (Cloudflare) s potvrzením od Raspberry – odpověď přijde, až světlo skutečně přepne
            if (sendRelay(ac, name, on)) {
                try { TileService.getUpdater(ac).requestUpdate(LightsTile.class); } catch (Exception ignored) { }
                return;
            }
            send(ac, name, on);                                            // záloha: ntfy (jako dřív)
            for (int k = 0; k < 10; k++) {                                 // ~30 s čekat na potvrzení od Raspberry
                try { Thread.sleep(3000); } catch (InterruptedException ignored) { }
                if (fetch(ac, true) && !pending(ac, i)) break;
            }
            try { TileService.getUpdater(ac).requestUpdate(LightsTile.class); } catch (Exception ignored) { }
        }).start();
    }

    static boolean pending(Context c, int i) {
        SharedPreferences p = Data.prefs(c);
        long t = p.getLong("lt_pend_t_" + i, 0);
        if (t == 0 || System.currentTimeMillis() - t > 45_000) return false;
        Object[] L = light(cached(c), i);
        JSONObject d = cached(c);
        boolean confirmed = L != null && d != null && d.optLong("t", 0) * 1000 >= t - 1000 && ((int) L[1] == 1) == p.getBoolean("lt_pend_on_" + i, false);
        if (confirmed) p.edit().remove("lt_pend_t_" + i).apply();
        return !confirmed;
    }

    /** 1.17: povel přes prostředníka (adresa a klíč pro hodinky jsou ve zprávě od hlídače). true = Raspberry povel potvrdilo
     *  (nový stav světel se hned uloží). false = nejde (není adresa, nedostupný prostředník, Raspberry nepotvrdilo) → záloha přes ntfy. */
    static boolean sendRelay(Context c, String name, boolean on) {
        JSONObject d = Data.cached(c);
        JSONObject rl = d == null ? null : d.optJSONObject("rl");
        if (rl == null) return false;
        String u = rl.optString("u"), k = rl.optString("k");
        if (u.isEmpty() || k.isEmpty()) return false;
        HttpURLConnection con = null;
        try {
            con = (HttpURLConnection) new URL(u + "/cmd?k=" + k).openConnection();
            con.setConnectTimeout(5000);
            con.setReadTimeout(12000);
            con.setRequestMethod("POST");
            con.setDoOutput(true);
            con.setRequestProperty("Content-Type", "application/json");
            JSONObject o = new JSONObject();
            o.put("n", name);
            o.put("on", on);
            try (OutputStream os = con.getOutputStream()) { os.write(o.toString().getBytes(StandardCharsets.UTF_8)); }
            if (con.getResponseCode() != 200) return false;
            StringBuilder sb = new StringBuilder();
            try (BufferedReader r = new BufferedReader(new InputStreamReader(con.getInputStream(), StandardCharsets.UTF_8))) {
                String ln;
                while ((ln = r.readLine()) != null) sb.append(ln);
            }
            JSONObject r = new JSONObject(sb.toString());
            if (!r.optBoolean("ok")) return false;
            JSONObject lt = new JSONObject(r.optString("lt", "{}"));
            if (lt.optJSONArray("lt") == null) return false;
            Data.prefs(c).edit().putString("lt_json", lt.toString()).apply();
            return true;
        } catch (Exception e) {
            return false;
        } finally {
            if (con != null) con.disconnect();
        }
    }

    static void send(Context c, String name, boolean on) {
        String topic = Data.topic(c);
        if (topic.isEmpty()) return;
        HttpURLConnection con = null;
        try {
            con = (HttpURLConnection) new URL("https://ntfy.sh/" + topic + "-cmd").openConnection();
            con.setConnectTimeout(8000);
            con.setReadTimeout(8000);
            con.setRequestMethod("POST");
            con.setDoOutput(true);
            con.setRequestProperty("Priority", "1");
            JSONObject o = new JSONObject();
            o.put("n", name);
            o.put("on", on);
            o.put("t", System.currentTimeMillis() / 1000);
            o.put("why", "hodinky");
            try (OutputStream os = con.getOutputStream()) { os.write(o.toString().getBytes(StandardCharsets.UTF_8)); }
            con.getResponseCode();
        } catch (Exception ignored) {
        } finally {
            if (con != null) con.disconnect();
        }
    }

    /** Stáhne poslední stav světel z ntfy <téma>-lt (nejvýš jednou za 20 s, když force tak hned). true = něco nového. */
    static boolean fetch(Context c, boolean force) {
        String topic = Data.topic(c);
        SharedPreferences p = Data.prefs(c);
        long now = System.currentTimeMillis();
        if (topic.isEmpty() || (!force && now - p.getLong("lt_fetched", 0) < 20_000)) return false;
        p.edit().putLong("lt_fetched", now).apply();
        HttpURLConnection con = null;
        try {
            con = (HttpURLConnection) new URL("https://ntfy.sh/" + topic + "-lt/json?poll=1&since=12h").openConnection();
            con.setConnectTimeout(8000);
            con.setReadTimeout(8000);
            JSONObject last = null;
            try (BufferedReader r = new BufferedReader(new InputStreamReader(con.getInputStream(), StandardCharsets.UTF_8))) {
                String ln;
                while ((ln = r.readLine()) != null) {
                    if (ln.isEmpty()) continue;
                    JSONObject m = new JSONObject(ln);
                    if ("message".equals(m.optString("event"))) last = m;
                }
            }
            if (last == null) return false;
            JSONObject d = new JSONObject(last.optString("message", "{}"));
            JSONObject old = cached(c);
            if (old != null && old.optLong("t", 0) >= d.optLong("t", 0)) return false;
            p.edit().putString("lt_json", d.toString()).apply();
            return true;
        } catch (Exception e) {
            return false;
        } finally {
            if (con != null) con.disconnect();
        }
    }

    static void background(Context c0, boolean force) {
        final Context c = c0.getApplicationContext();
        new Thread(() -> {
            if (fetch(c, force)) {
                try { TileService.getUpdater(c).requestUpdate(LightsTile.class); } catch (Exception ignored) { }
            }
        }).start();
    }

    static TileBuilders.Tile tile(Context c, float wDp) {
        JSONObject d = cached(c);
        LayoutElementBuilders.Column.Builder col = new LayoutElementBuilders.Column.Builder()
                .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER);
        if (Data.topic(c).isEmpty()) {
            col.addContent(text("Otevři aplikaci Chata\na zadej téma ntfy", 14, WHITE, 3));
        } else if (d == null) {
            col.addContent(text("Světla", 16, WHITE, 1));
            col.addContent(text("čekám na stav z Raspberry…", 12, GREY, 2));
        } else {
            float bw = wDp * 0.38f, bh = wDp * 0.27f, gap = wDp * 0.03f;
            for (int row = 0; row < 2; row++) {
                LayoutElementBuilders.Row.Builder r = new LayoutElementBuilders.Row.Builder();
                for (int k = 0; k < 2; k++) {
                    int i = row * 2 + k;
                    if (k == 1) r.addContent(new LayoutElementBuilders.Spacer.Builder().setWidth(DimensionBuilders.dp(gap)).build());
                    r.addContent(button(c, d, i, bw, bh));
                }
                if (row == 1) col.addContent(new LayoutElementBuilders.Spacer.Builder().setHeight(DimensionBuilders.dp(gap)).build());
                col.addContent(r.build());
            }
            long m = (System.currentTimeMillis() / 1000 - d.optLong("t", 0)) / 60;
            col.addContent(new LayoutElementBuilders.Spacer.Builder().setHeight(DimensionBuilders.dp(4)).build());
            col.addContent(text(m < 1 ? "stav teď" : m < 60 ? "stav před " + m + " min" : "stav před " + (m / 60) + " h", 11, m > 60 ? 0xFFFFB020 : GREY, 1));
        }
        boolean wait = false;
        for (int i = 0; i < KEYS.length; i++) wait |= Data.prefs(c).getLong("lt_pend_t_" + i, 0) > System.currentTimeMillis() - 45_000;
        return new TileBuilders.Tile.Builder()
                .setResourcesVersion("1")
                .setFreshnessIntervalMillis(wait ? 10_000L : 5 * 60_000L)
                .setTileTimeline(TimelineBuilders.Timeline.fromLayoutElement(new LayoutElementBuilders.Box.Builder()
                        .setWidth(DimensionBuilders.expand()).setHeight(DimensionBuilders.expand())
                        .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                        .setVerticalAlignment(LayoutElementBuilders.VERTICAL_ALIGN_CENTER)
                        .addContent(col.build()).build()))
                .build();
    }

    private static LayoutElementBuilders.LayoutElement button(Context c, JSONObject d, int i, float w, float h) {
        Object[] L = light(d, i);
        boolean has = L != null, on = has && (int) L[1] == 1;
        boolean pend = has && pending(c, i);
        if (pend) on = Data.prefs(c).getBoolean("lt_pend_on_" + i, on);
        ModifiersBuilders.Modifiers.Builder mb = new ModifiersBuilders.Modifiers.Builder()
                .setBackground(new ModifiersBuilders.Background.Builder()
                        .setColor(ColorBuilders.argb(!has ? 0xFF1A1F28 : on ? ON_BG : OFF_BG))
                        .setCorner(new ModifiersBuilders.Corner.Builder().setRadius(DimensionBuilders.dp(h / 2.6f)).build())
                        .build());
        if (pend) mb.setBorder(new ModifiersBuilders.Border.Builder().setWidth(DimensionBuilders.dp(3)).setColor(ColorBuilders.argb(PEND)).build());
        if (has) mb.setClickable(new ModifiersBuilders.Clickable.Builder()
                .setId("lt:" + i)
                .setOnClick(new ActionBuilders.LoadAction.Builder().build())
                .build());
        int fg = !has ? 0xFF555C68 : on ? 0xFF222222 : WHITE;
        return new LayoutElementBuilders.Box.Builder()
                .setWidth(DimensionBuilders.dp(w)).setHeight(DimensionBuilders.dp(h))
                .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                .setVerticalAlignment(LayoutElementBuilders.VERTICAL_ALIGN_CENTER)
                .setModifiers(mb.build())
                .addContent(new LayoutElementBuilders.Column.Builder()
                        .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                        .addContent(text(NAMES[i], 15, fg, 1))
                        .addContent(text(!has ? "–" : pend ? "⏳" : on ? "svítí" : "zhasnuto", 12, fg, 1))
                        .build())
                .build();
    }

    private static LayoutElementBuilders.LayoutElement text(String s, float sp, int color, int lines) {
        return new LayoutElementBuilders.Text.Builder()
                .setText(s)
                .setFontStyle(new LayoutElementBuilders.FontStyle.Builder()
                        .setSize(DimensionBuilders.sp(sp))
                        .setWeight(LayoutElementBuilders.FONT_WEIGHT_BOLD)
                        .setColor(ColorBuilders.argb(color))
                        .build())
                .setMaxLines(lines)
                .setMultilineAlignment(LayoutElementBuilders.TEXT_ALIGN_CENTER)
                .build();
    }
}
