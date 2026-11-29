package cz.petr.chatapoloha;

import android.content.Context;
import android.content.SharedPreferences;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Nastavení a krátký deník (posledních ~30 řádků). Topic a poloha chaty jsou jen v telefonu, ne v kódu. */
final class Prefs {
    static SharedPreferences get(Context c) { return c.getSharedPreferences("p", Context.MODE_PRIVATE); }
    static String topic(Context c) { return get(c).getString("topic", "").trim(); }

    static synchronized void log(Context c, String s) {
        String line = new SimpleDateFormat("d. M. HH:mm", Locale.getDefault()).format(new Date()) + "  " + s;
        String old = get(c).getString("log", "");
        String[] L = old.isEmpty() ? new String[0] : old.split("\n");
        StringBuilder b = new StringBuilder(line);
        for (int i = 0; i < Math.min(L.length, 29); i++) b.append('\n').append(L[i]);
        get(c).edit().putString("log", b.toString()).apply();
    }
}
