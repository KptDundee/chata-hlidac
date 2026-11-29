package cz.petr.chatapoloha;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

import com.google.android.gms.location.Geofence;
import com.google.android.gms.location.GeofenceStatusCodes;
import com.google.android.gms.location.GeofencingEvent;

/** Vjezd do okruhu = „prijezd“, výjezd = „odjezd“ → odeslání přes SendJob (počká na signál, když zrovna není). */
public class GeoReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        GeofencingEvent ev = GeofencingEvent.fromIntent(i);
        if (ev == null) return;
        if (ev.hasError()) {
            Prefs.log(c, "Chyba hlídání: " + GeofenceStatusCodes.getStatusCodeString(ev.getErrorCode()));
            if (ev.getErrorCode() == GeofenceStatusCodes.GEOFENCE_NOT_AVAILABLE) Prefs.get(c).edit().putBoolean("reregister", true).apply();
            return;
        }
        int t = ev.getGeofenceTransition();
        String msg = t == Geofence.GEOFENCE_TRANSITION_ENTER ? "prijezd" : t == Geofence.GEOFENCE_TRANSITION_EXIT ? "odjezd" : null;
        if (msg == null) return;
        Prefs.log(c, msg.equals("prijezd") ? "Vjezd do okruhu → posílám „prijezd“" : "Výjezd z okruhu → posílám „odjezd“");
        // 1.1 (17:23 výjezd, odesláno až 17:38 – Android úlohu odložil): poslat hned; jen když to nevyjde, úloha systému (počká na signál)
        final PendingResult pr = goAsync();
        new Thread(() -> {
            String err = SendJob.send(c, msg);
            if (err == null) Prefs.log(c, "„" + msg + "“ odesláno");
            else { Prefs.log(c, "„" + msg + "“ hned nešlo (" + err + ") – pošle se, až bude signál"); SendJob.enqueue(c, msg); }
            pr.finish();
        }, "geo-send").start();
    }
}
