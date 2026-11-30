package cz.petr.chatapoloha;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Po restartu telefonu (a po aktualizaci aplikace) Android hlídání okruhu zruší – zapnout znovu, pokud bylo zapnuté. */
public class BootReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        Prefs.get(c).edit().putLong("trip_t", 0).apply();          // 1.2: po restartu režim cesty neběží
        if (!Prefs.get(c).getBoolean("on", false)) return;
        String err = Geo.register(c);
        if (err != null) Prefs.log(c, "Po restartu nejde zapnout hlídání: " + err);
    }
}
