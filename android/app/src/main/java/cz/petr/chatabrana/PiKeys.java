package cz.petr.chatabrana;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.LinkAddress;
import android.net.LinkProperties;
import android.net.Network;
import android.net.NetworkCapabilities;

import org.json.JSONObject;

import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.Inet4Address;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;

import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/**
 * 1.9.30 (Raspberry krok 4, Petr: varianta B – „nic neopisovat“): předá klíče teploměrů Xiaomi a měniče Victron
 * Raspberry na chatě – přímo po Wi‑Fi chaty (mimo chatu nic neodejde). Raspberry najde podle portu 8099 v místní síti,
 * klíče pošle zašifrované AES-GCM klíčem SHA-256("chata-ble|" + klíč prostředníka) – přečíst je umí jen Raspberry.
 */
public final class PiKeys {
    static final int PORT = 8099;

    private PiKeys() {}

    /** Běží na pozadí (síť); vrací text pro uživatele. */
    public static String send(Context ctx) {
        try {
            String rl = Prefs.get(ctx).getString("relay", "");
            if (!rl.contains("|")) return "Flip ještě nemá klíč prostředníka – spusť bránu a počkej pár minut.";
            String x = Prefs.s(ctx, Prefs.XIAOMI), vm = Prefs.s(ctx, Prefs.VICTRON_MAC), vk = Prefs.s(ctx, Prefs.VICTRON_KEY);
            if (x.isEmpty() && vk.isEmpty()) return "V nastavení nejsou žádné klíče (teploměry ani Victron).";
            String pi = find(ctx);
            if (pi == null) return "Raspberry jsem v síti chaty nenašel (port " + PORT + "). Je zapnuté, na stejné Wi‑Fi a má verzi 0.13+?";
            JSONObject o = new JSONObject().put("x", x).put("vm", vm).put("vk", vk).put("t", System.currentTimeMillis() / 1000);
            byte[] key = MessageDigest.getInstance("SHA-256").digest(("chata-ble|" + rl.substring(rl.indexOf('|') + 1)).getBytes(StandardCharsets.UTF_8));
            byte[] iv = new byte[12];
            new SecureRandom().nextBytes(iv);
            Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
            c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, iv));
            byte[] ct = c.doFinal(o.toString().getBytes(StandardCharsets.UTF_8));
            String body = java.util.Base64.getEncoder().encodeToString(iv) + "." + java.util.Base64.getEncoder().encodeToString(ct);
            HttpURLConnection h = (HttpURLConnection) new URL("http://" + pi + ":" + PORT + "/ble").openConnection();
            h.setConnectTimeout(5000);
            h.setReadTimeout(10000);
            h.setRequestMethod("POST");
            h.setDoOutput(true);
            byte[] b = body.getBytes(StandardCharsets.UTF_8);
            h.setRequestProperty("Content-Type", "text/plain");
            h.setFixedLengthStreamingMode(b.length);
            try (OutputStream os = h.getOutputStream()) { os.write(b); }
            int code = h.getResponseCode();
            InputStream is = code < 400 ? h.getInputStream() : h.getErrorStream();
            String resp = is == null ? "" : new String(readAll(is), StandardCharsets.UTF_8);
            Prefs.log(ctx, "Klíče pro Raspberry (" + pi + "): " + code + " " + resp);
            return (code == 200 ? "" : "Chyba " + code + ": ") + resp;
        } catch (Exception e) {
            return "Nepovedlo se: " + e.getClass().getSimpleName() + " " + e.getMessage();
        }
    }

    private static byte[] readAll(InputStream is) throws Exception {
        java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
        byte[] buf = new byte[1024];
        int n;
        while ((n = is.read(buf)) > 0) bo.write(buf, 0, n);
        return bo.toByteArray();
    }

    /** Projde místní síť Wi‑Fi (/24) a najde zařízení s otevřeným portem 8099, které se ohlásí „chata-pi“. */
    static String find(Context ctx) throws Exception {
        String prefix = null;
        ConnectivityManager cm = ctx.getSystemService(ConnectivityManager.class);
        for (Network n : cm.getAllNetworks()) {
            NetworkCapabilities nc = cm.getNetworkCapabilities(n);
            if (nc == null || !nc.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) continue;
            LinkProperties lp = cm.getLinkProperties(n);
            if (lp == null) continue;
            for (LinkAddress la : lp.getLinkAddresses())
                if (la.getAddress() instanceof Inet4Address) {
                    String a = la.getAddress().getHostAddress();
                    prefix = a.substring(0, a.lastIndexOf('.') + 1);
                }
        }
        if (prefix == null) prefix = "192.168.0.";
        ExecutorService ex = Executors.newFixedThreadPool(48);
        List<Future<String>> fs = new ArrayList<>();
        for (int i = 1; i < 255; i++) {
            final String ip = prefix + i;
            fs.add(ex.submit(() -> {
                try (Socket s = new Socket()) {
                    s.connect(new InetSocketAddress(ip, PORT), 600);
                } catch (Exception e) { return null; }
                try {
                    HttpURLConnection h = (HttpURLConnection) new URL("http://" + ip + ":" + PORT + "/").openConnection();
                    h.setConnectTimeout(2000);
                    h.setReadTimeout(3000);
                    String r = new String(readAll(h.getInputStream()), StandardCharsets.UTF_8);
                    return r.startsWith("chata-pi") ? ip : null;
                } catch (Exception e) { return null; }
            }));
        }
        String found = null;
        for (Future<String> f : fs) {
            try { String r = f.get(8, TimeUnit.SECONDS); if (r != null && found == null) found = r; } catch (Exception ignored) { }
        }
        ex.shutdownNow();
        return found;
    }
}
