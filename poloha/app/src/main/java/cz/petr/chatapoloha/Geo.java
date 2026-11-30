package cz.petr.chatapoloha;

import android.Manifest;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;

import com.google.android.gms.location.Geofence;
import com.google.android.gms.location.GeofencingClient;
import com.google.android.gms.location.GeofencingRequest;
import com.google.android.gms.location.LocationServices;

/** Systémové hlídání okruhu (Google Play služby) – baterii skoro nezatěžuje; po restartu telefonu se zapne znovu. */
final class Geo {
    static final String ID = "chata";

    static PendingIntent pi(Context c) {
        return PendingIntent.getBroadcast(c, 0, new Intent(c, GeoReceiver.class),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_MUTABLE);   // geofence vyžaduje MUTABLE
    }

    static boolean perms(Context c) {
        return c.checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
            && c.checkSelfPermission(Manifest.permission.ACCESS_BACKGROUND_LOCATION) == PackageManager.PERMISSION_GRANTED;
    }

    /** Zapne hlídání podle uloženého nastavení. Vrací null, nebo důvod, proč to nejde. */
    @SuppressWarnings("MissingPermission")
    static String register(Context c) {
        SharedPreferences p = Prefs.get(c);
        double lat = Double.longBitsToDouble(p.getLong("lat", Double.doubleToLongBits(Double.NaN)));
        double lon = Double.longBitsToDouble(p.getLong("lon", Double.doubleToLongBits(Double.NaN)));
        float r = p.getFloat("r", 2000f);
        if (Double.isNaN(lat) || Double.isNaN(lon)) return "chybí poloha chaty";
        if (Prefs.topic(c).isEmpty()) return "chybí ntfy topic";
        if (!perms(c)) return "chybí oprávnění k poloze (Povolit vždy)";
        Geofence g = new Geofence.Builder()
                .setRequestId(ID)
                .setCircularRegion(lat, lon, r)
                .setExpirationDuration(Geofence.NEVER_EXPIRE)
                .setTransitionTypes(Geofence.GEOFENCE_TRANSITION_ENTER | Geofence.GEOFENCE_TRANSITION_EXIT)
                .setNotificationResponsiveness(60_000)
                .build();
        GeofencingRequest req = new GeofencingRequest.Builder().setInitialTrigger(0).addGeofence(g).build();
        GeofencingClient gc = LocationServices.getGeofencingClient(c);
        gc.addGeofences(req, pi(c))
          .addOnSuccessListener(v -> { p.edit().putBoolean("on", true).apply(); Prefs.log(c, "Hlídání okruhu zapnuto (" + Math.round(r) + " m)"); Beat.schedule(c); })
          .addOnFailureListener(e -> Prefs.log(c, "Hlídání se nepodařilo zapnout: " + e.getMessage()));
        return null;
    }

    static void unregister(Context c) {
        LocationServices.getGeofencingClient(c).removeGeofences(pi(c));
        Prefs.get(c).edit().putBoolean("on", false).apply();
        Beat.cancel(c);
        Prefs.log(c, "Hlídání okruhu vypnuto");
    }
}
