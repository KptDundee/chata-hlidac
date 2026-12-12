package cz.petr.chatahodinky;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;

import androidx.annotation.NonNull;
import androidx.concurrent.futures.CallbackToFutureAdapter;
import androidx.wear.protolayout.ActionBuilders;
import androidx.wear.protolayout.ColorBuilders;
import androidx.wear.protolayout.DeviceParametersBuilders;
import androidx.wear.protolayout.DimensionBuilders;
import androidx.wear.protolayout.LayoutElementBuilders;
import androidx.wear.protolayout.ModifiersBuilders;
import androidx.wear.protolayout.ResourceBuilders;
import androidx.wear.protolayout.TimelineBuilders;
import androidx.wear.tiles.RequestBuilders;
import androidx.wear.tiles.TileBuilders;
import androidx.wear.tiles.TileService;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;

/** 1.12 (Petr: „obrázek chaty i do hodinek – varianta A“): druhá dlaždice – obrázek chaty, stejný jako na super stránce.
 *  Kreslí ho hlídač (web v Chrome bez okna) a posílá jako přílohu do ntfy <téma>-obrazek; tady se jen stáhne a ukáže.
 *  Ťuknutí = změřit hned (jako u dlaždice Chata), nový obrázek přijde s dalším během hlídače. */
public class SceneTile extends TileService {
    private static final int GREY = 0xFFAAAAAA, WHITE = 0xFFFFFFFF;
    private static final String IMG = "scene";
    private static final float W_PART = 1f;   // 1.13: obrázek je kulatý přes celý displej (hlídač 6.335+)

    /** 1.15: druh obrázku – "" obrázek chaty (ntfy -obrazek), "in" schéma „V chatě“ z karty Spotřeba dnes (-vnitrek, InsideTile). */
    String key() { return ""; }

    String title() { return "Obrázek chaty"; }

    static String suffix(String k) { return k.isEmpty() ? "-obrazek" : "-vnitrek"; }

    @NonNull
    @Override
    protected com.google.common.util.concurrent.ListenableFuture<TileBuilders.Tile> onTileRequest(@NonNull RequestBuilders.TileRequest req) {
        return CallbackToFutureAdapter.getFuture(completer -> {
            // 1.14: hned z uloženého obrázku; stažení nového na pozadí (Data.background), pak se dlaždice obnoví sama
            completer.set(tile(req.getDeviceConfiguration()));
            Data.background(this, "refresh".equals(req.getCurrentState().getLastClickableId()));
            return "chata-scene-tile";
        });
    }

    @NonNull
    @Override
    protected com.google.common.util.concurrent.ListenableFuture<ResourceBuilders.Resources> onTileResourcesRequest(@NonNull RequestBuilders.ResourcesRequest req) {
        return CallbackToFutureAdapter.getFuture(completer -> {
            new Thread(() -> {
                try {
                    ResourceBuilders.Resources.Builder rb = new ResourceBuilders.Resources.Builder().setVersion(req.getVersion());
                    DeviceParametersBuilders.DeviceParameters dp = req.getDeviceConfiguration();
                    int wPx = Math.min(400, Math.round(dp.getScreenWidthDp() * dp.getScreenDensity() * W_PART));   // RGB 565: 400×400 = 320 kB
                    Bitmap b = BitmapFactory.decodeFile(file(this, key()).getPath());
                    if (b != null && wPx > 0) {
                        int hPx = Math.round(wPx * (float) b.getHeight() / b.getWidth());
                        Bitmap s = Bitmap.createScaledBitmap(b, wPx, hPx, true).copy(Bitmap.Config.RGB_565, false);
                        ByteBuffer buf = ByteBuffer.allocate(s.getByteCount());
                        s.copyPixelsToBuffer(buf);
                        rb.addIdToImageMapping(IMG, new ResourceBuilders.ImageResource.Builder()
                                .setInlineResource(new ResourceBuilders.InlineImageResource.Builder()
                                        .setData(buf.array())
                                        .setWidthPx(wPx)
                                        .setHeightPx(hPx)
                                        .setFormat(ResourceBuilders.IMAGE_FORMAT_RGB_565)
                                        .build())
                                .build());
                    }
                    completer.set(rb.build());
                } catch (Exception e) {
                    completer.setException(e);
                }
            }).start();
            return "chata-scene-res";
        });
    }

    private TileBuilders.Tile tile(DeviceParametersBuilders.DeviceParameters dp) {
        long imgT = Data.prefs(this).getLong("scene_t" + key(), 0);
        boolean has = imgT > 0 && file(this, key()).exists();
        LayoutElementBuilders.Column.Builder col = new LayoutElementBuilders.Column.Builder()
                .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER);
        if (Data.topic(this).isEmpty()) {
            col.addContent(text("Otevři aplikaci Chata\na zadej téma ntfy", 14, WHITE, 3));
        } else if (!has) {
            col.addContent(text(title(), 15, WHITE, 1));
            col.addContent(text("zatím nedorazil – ťukni", 12, GREY, 1));
        } else {
            float w = dp.getScreenWidthDp() * W_PART;
            long m = (System.currentTimeMillis() / 1000 - imgT) / 60;
            String age = m < 1 ? "teď" : m < 60 ? "před " + m + " min" : m < 48 * 60 ? "před " + (m / 60) + " h" : "starý obrázek";
            boolean wait = System.currentTimeMillis() - Data.prefs(this).getLong("wake_t", 0) < 5 * 60_000 && imgT * 1000 < Data.prefs(this).getLong("wake_t", 0);
            // obrázek přes celý displej, stáří dole přes něj (v obrázku je tam černý pruh)
            return wrap(new LayoutElementBuilders.Box.Builder()
                    .setWidth(DimensionBuilders.expand())
                    .setHeight(DimensionBuilders.expand())
                    .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                    .setVerticalAlignment(LayoutElementBuilders.VERTICAL_ALIGN_BOTTOM)
                    .addContent(new LayoutElementBuilders.Box.Builder()
                            .setWidth(DimensionBuilders.expand())
                            .setHeight(DimensionBuilders.expand())
                            .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                            .setVerticalAlignment(LayoutElementBuilders.VERTICAL_ALIGN_CENTER)
                            .addContent(new LayoutElementBuilders.Image.Builder()
                                    .setResourceId(IMG)
                                    .setWidth(DimensionBuilders.dp(w))
                                    .setHeight(DimensionBuilders.dp(w))
                                    .setContentScaleMode(LayoutElementBuilders.CONTENT_SCALE_MODE_FIT)
                                    .build())
                            .build())
                    .addContent(new LayoutElementBuilders.Column.Builder()
                            .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                            .addContent(text(wait ? "⏳ měří se…" : age, 12, m > 60 ? 0xFFFFB020 : GREY, 1))
                            .addContent(new LayoutElementBuilders.Spacer.Builder().setHeight(DimensionBuilders.dp(w * 0.05f)).build())
                            .build())
                    .build(), imgT);
        }
        return wrap(col.build(), imgT);
    }

    private TileBuilders.Tile wrap(LayoutElementBuilders.LayoutElement content, long imgT) {
        LayoutElementBuilders.Box root = new LayoutElementBuilders.Box.Builder()
                .setWidth(DimensionBuilders.expand())
                .setHeight(DimensionBuilders.expand())
                .setHorizontalAlignment(LayoutElementBuilders.HORIZONTAL_ALIGN_CENTER)
                .setVerticalAlignment(LayoutElementBuilders.VERTICAL_ALIGN_CENTER)
                .setModifiers(new ModifiersBuilders.Modifiers.Builder()
                        .setClickable(new ModifiersBuilders.Clickable.Builder()
                                .setId("refresh")
                                .setOnClick(new ActionBuilders.LoadAction.Builder().build())
                                .build())
                        .build())
                .addContent(content)
                .build();
        boolean wait = System.currentTimeMillis() - Data.prefs(this).getLong("wake_t", 0) < 5 * 60_000;
        return new TileBuilders.Tile.Builder()
                .setResourcesVersion("s" + key() + imgT)          // nový obrázek = nová verze → hodinky si vyžádají nová data obrázku
                .setFreshnessIntervalMillis(wait ? 60 * 1000L : 10 * 60 * 1000L)
                .setTileTimeline(TimelineBuilders.Timeline.fromLayoutElement(root))
                .build();
    }

    static File file(Context c, String k) {
        return new File(c.getFilesDir(), k.isEmpty() ? "chata.jpg" : "chata_" + k + ".jpg");
    }

    /** Stáhne nejnovější obrázek z ntfy (nejvýš jednou za minutu, po ťuknutí za 20 s); při chybě zůstane starý. */
    static boolean fresh(Context c, String k) {
        String topic = Data.topic(c);
        long now = System.currentTimeMillis();
        long gap = now - Data.prefs(c).getLong("wake_t", 0) < 5 * 60_000 ? 20_000 : 60_000;
        if (topic.isEmpty() || now - Data.prefs(c).getLong("scene_fetched" + k, 0) < gap) return false;
        Data.prefs(c).edit().putLong("scene_fetched" + k, now).apply();
        HttpURLConnection con = null;
        try {
            long since = Math.max(Data.prefs(c).getLong("scene_t" + k, 0) + 1, now / 1000 - 3 * 3600);   // jen novější zprávy
            con = (HttpURLConnection) new URL("https://ntfy.sh/" + topic + suffix(k) + "/json?poll=1&since=" + since).openConnection();
            con.setConnectTimeout(8000);
            con.setReadTimeout(8000);
            JSONObject last = null;
            try (BufferedReader r = new BufferedReader(new InputStreamReader(con.getInputStream(), StandardCharsets.UTF_8))) {
                String ln;
                while ((ln = r.readLine()) != null) {
                    if (ln.isEmpty()) continue;
                    JSONObject m = new JSONObject(ln);
                    if ("message".equals(m.optString("event")) && m.optJSONObject("attachment") != null) last = m;
                }
            }
            con.disconnect();
            con = null;
            if (last == null) return false;
            long t = last.optLong("time", 0);
            if (t <= Data.prefs(c).getLong("scene_t" + k, 0) && file(c, k).exists()) return false;   // tenhle už máme
            String url = last.getJSONObject("attachment").optString("url");
            if (url.isEmpty()) return false;
            con = (HttpURLConnection) new URL(url).openConnection();
            con.setConnectTimeout(8000);
            con.setReadTimeout(15000);
            File tmp = new File(c.getFilesDir(), "chata" + k + ".part");
            try (InputStream in = con.getInputStream(); FileOutputStream out = new FileOutputStream(tmp)) {
                byte[] b = new byte[16384];
                int n;
                while ((n = in.read(b)) > 0) out.write(b, 0, n);
            }
            if (BitmapFactory.decodeFile(tmp.getPath()) == null) { tmp.delete(); return false; }   // nedostáhnuto / ne obrázek
            if (tmp.renameTo(file(c, k))) {
                Data.prefs(c).edit().putLong("scene_t" + k, t).apply();
                return true;
            }
        } catch (Exception ignored) {
        } finally {
            if (con != null) con.disconnect();
        }
        return false;
    }

    private static LayoutElementBuilders.LayoutElement text(String s, float sp, int color, int lines) {
        return new LayoutElementBuilders.Text.Builder()
                .setText(s)
                .setFontStyle(new LayoutElementBuilders.FontStyle.Builder()
                        .setSize(DimensionBuilders.sp(sp))
                        .setColor(ColorBuilders.argb(color))
                        .build())
                .setMaxLines(lines)
                .setMultilineAlignment(LayoutElementBuilders.TEXT_ALIGN_CENTER)
                .build();
    }
}
