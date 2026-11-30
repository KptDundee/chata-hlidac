package cz.petr.chatapoloha;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.graphics.Typeface;
import android.os.Bundle;
import android.text.InputType;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Locale;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Jedna obrazovka: ntfy topic, poloha chaty (vložená z Map Google), okruh, zapnout / vypnout, test, deník. */
public class MainActivity extends Activity {
    private EditText topic, pos, rad;
    private TextView status, log;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        int pad = dp(16);
        LinearLayout L = new LinearLayout(this);
        L.setOrientation(LinearLayout.VERTICAL);
        L.setPadding(pad, pad, pad, pad);

        TextView h = new TextView(this);
        h.setText("📍 Chata poloha");
        h.setTextSize(24); h.setTypeface(null, Typeface.BOLD);
        L.addView(h);
        TextView about = new TextView(this);
        about.setText("Když vjedeš do okruhu kolem chaty, pošle hlídači „prijezd“, když z něj vyjedeš, „odjezd“. Nic jiného nedělá.");
        about.setPadding(0, dp(4), 0, dp(12));
        L.addView(about);

        status = new TextView(this);
        status.setTextSize(16); status.setTypeface(null, Typeface.BOLD);
        status.setPadding(0, 0, 0, dp(12));
        L.addView(status);

        L.addView(label("ntfy topic (stejný jako v Bráně na Flipu, bez -geo)"));
        topic = edit(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS | InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD);
        L.addView(topic);
        L.addView(label("Poloha chaty – vlož čísla z Map Google, např. 50.09825, 14.52036"));
        pos = edit(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        L.addView(pos);
        L.addView(label("Okruh v metrech"));
        rad = edit(InputType.TYPE_CLASS_NUMBER);
        L.addView(rad);

        L.addView(button("Uložit a zapnout hlídání", v -> saveAndStart()));
        L.addView(button("🚗 Jedu na chatu (poloha každou minutu, nejdéle 2 h)", v -> trip()));
        L.addView(button("Zastavit režim cesty", v -> { Trip.stop(this, "zastaveno"); refresh(); }));
        L.addView(button("Poslat test (jen ověří spojení)", v -> test()));
        L.addView(button("Vypnout hlídání", v -> { Geo.unregister(this); refresh(); }));

        TextView lh = label("Deník");
        lh.setPadding(0, dp(16), 0, dp(4));
        L.addView(lh);
        log = new TextView(this);
        log.setTypeface(Typeface.MONOSPACE);
        log.setTextSize(12);
        L.addView(log);

        ScrollView sv = new ScrollView(this);
        sv.addView(L);
        setContentView(sv);

        var p = Prefs.get(this);
        topic.setText(p.getString("topic", ""));
        if (p.contains("lat")) pos.setText(String.format(Locale.US, "%.5f, %.5f",
                Double.longBitsToDouble(p.getLong("lat", 0)), Double.longBitsToDouble(p.getLong("lon", 0))));
        rad.setText(String.valueOf(Math.round(p.getFloat("r", 2000f))));
    }

    @Override
    protected void onResume() {
        super.onResume();
        // po návratu z nastavení oprávnění / pro jistotu (Android hlídání občas zruší) zapnout znovu
        if (Prefs.get(this).getBoolean("on", false) && Geo.perms(this)) { Geo.register(this); Beat.beat(this, null); }
        else if (Prefs.get(this).getBoolean("want", false) && Geo.perms(this)) { Geo.register(this); Prefs.get(this).edit().putBoolean("want", false).apply(); }
        refresh();
    }

    private void saveAndStart() {
        double[] ll = parse(pos.getText().toString());
        if (ll == null) { status.setText("⚠️ Poloha chaty: vlož dvě čísla, např. 50.09825, 14.52036"); return; }
        float r;
        try { r = Math.max(200, Float.parseFloat(rad.getText().toString().trim())); } catch (Exception e) { r = 2000; }
        String t = topic.getText().toString().trim().replaceAll("^https?://ntfy\\.sh/", "").replaceAll("-geo$", "");
        if (t.isEmpty()) { status.setText("⚠️ Vyplň ntfy topic"); return; }
        Prefs.get(this).edit().putString("topic", t)
                .putLong("lat", Double.doubleToLongBits(ll[0])).putLong("lon", Double.doubleToLongBits(ll[1]))
                .putFloat("r", r).putBoolean("want", true).apply();
        topic.setText(t);
        askPerms();
    }

    /** Nejdřív poloha při používání, pak „Povolit vždy“ (Android to vyžaduje ve dvou krocích). */
    private void askPerms() {
        if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) {
            status.setText("Povol přístup k poloze (přesná poloha).");
            requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION}, 1);
            return;
        }
        if (checkSelfPermission(Manifest.permission.ACCESS_BACKGROUND_LOCATION) != PackageManager.PERMISSION_GRANTED) {
            status.setText("V další obrazovce zvol „Povolit vždy“ a vrať se zpět.");
            requestPermissions(new String[]{Manifest.permission.ACCESS_BACKGROUND_LOCATION}, 2);
            return;
        }
        String err = Geo.register(this);
        Prefs.get(this).edit().putBoolean("want", false).apply();
        status.setText(err == null ? "Zapínám hlídání…" : "⚠️ " + err);
        status.postDelayed(this::refresh, 1500);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] res) {
        super.onRequestPermissionsResult(code, perms, res);
        if (code == 1 && res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED) askPerms();
        else if (code == 2 && res.length > 0 && res[0] == PackageManager.PERMISSION_GRANTED) askPerms();
        else refresh();
    }

    /** 1.2: režim cesty – oznámení potřebuje povolení (Android 13+), poloha „Povolit vždy“. */
    private void trip() {
        if (!Geo.perms(this)) { status.setText("⚠️ Nejdřív povol polohu „Povolit vždy“ – klepni na Uložit a zapnout"); return; }
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 3);
        }
        Trip.start(this);
        status.setText("🚗 Režim cesty běží – příjezd se pozná do minuty");
        status.postDelayed(this::refresh, 1500);
    }

    private void test() {
        status.setText("Posílám test…");
        new Thread(() -> {
            String err = SendJob.send(this, "test");
            Prefs.log(this, err == null ? "TEST odeslán" : "TEST se nepodařil: " + err);
            runOnUiThread(() -> { refresh(); status.setText(err == null ? "✓ Test odeslán – na Flipu by se měl do chvíle objevit v deníku Brány" : "⚠️ Test se nepodařil: " + err); });
        }).start();
    }

    private void refresh() {
        var p = Prefs.get(this);
        boolean on = p.getBoolean("on", false), perm = Geo.perms(this);
        long bt = p.getLong("beat_t", 0), ba = p.getLong("beat_age", -1);
        String beat = bt == 0 ? "" : "\nPoslední hlášení „žiju“: před " + Math.max(0, (System.currentTimeMillis() - bt) / 60000) + " min · poloha byla stará " + (ba < 0 ? "?" : ba + " min");
        status.setText((on && perm ? "✓ Hlídání okruhu běží" : !perm && p.contains("lat") ? "⚠️ Chybí oprávnění k poloze „Povolit vždy“ – klepni na Uložit a zapnout" : "Hlídání je vypnuté")
                + (Trip.running(this) ? "\n🚗 Režim cesty běží" : "") + beat);
        log.setText(p.getString("log", ""));
    }

    static double[] parse(String s) {
        Matcher m = Pattern.compile("-?\\d+(?:[.,]\\d+)?").matcher(s);
        double[] r = new double[2]; int n = 0;
        while (m.find() && n < 2) r[n++] = Double.parseDouble(m.group().replace(',', '.'));
        if (n < 2 || Math.abs(r[0]) > 90 || Math.abs(r[1]) > 180) return null;
        return r;
    }

    private TextView label(String s) { TextView t = new TextView(this); t.setText(s); t.setPadding(0, dp(8), 0, dp(2)); return t; }
    private EditText edit(int type) { EditText e = new EditText(this); e.setInputType(type); e.setSingleLine(true); return e; }
    private Button button(String s, View.OnClickListener l) {
        Button b = new Button(this); b.setText(s); b.setAllCaps(false); b.setOnClickListener(l);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(8); b.setLayoutParams(lp); return b;
    }
    private int dp(int v) { return Math.round(v * getResources().getDisplayMetrics().density); }
}
