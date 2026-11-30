package cz.petr.chatapoloha;

import android.annotation.SuppressLint;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ServiceInfo;
import android.location.Location;
import android.os.IBinder;
import android.os.Looper;

import com.google.android.gms.location.LocationCallback;
import com.google.android.gms.location.LocationRequest;
import com.google.android.gms.location.LocationResult;
import com.google.android.gms.location.LocationServices;
import com.google.android.gms.location.Priority;

/** 1.2 (Petr: „když se vracím, zapnu režim častější kontroly na dobu cesty – míň to vybíjí“): „🚗 Jedu na chatu“ – poloha
 *  každou minutu (úsporně: Wi‑Fi a vysílače, ne GPS), nejdéle 2 h. Jakmile je telefon v okruhu, pošle „prijezd“ a skončí.
 *  Po dobu cesty je v liště oznámení (Android to u polohy na pozadí vyžaduje). */
public class Trip extends Service {
    static final long MAX_MS = 2 * 60 * 60 * 1000L;
    private LocationCallback cb;
    private long t0;

    static boolean running(Context c) { return Prefs.get(c).getLong("trip_t", 0) > System.currentTimeMillis() - MAX_MS; }

    static void start(Context c) {
        Prefs.get(c).edit().putLong("trip_t", System.currentTimeMillis()).apply();
        c.startForegroundService(new Intent(c, Trip.class));
        Prefs.log(c, "🚗 Jedu na chatu – poloha každou minutu (nejdéle 2 h)");
        new Thread(() -> SendJob.send(c, "cesta", "-geohb")).start();
    }

    static void stop(Context c, String why) {
        if (Prefs.get(c).getLong("trip_t", 0) == 0) return;
        Prefs.get(c).edit().putLong("trip_t", 0).apply();
        c.stopService(new Intent(c, Trip.class));
        Prefs.log(c, "Režim cesty skončil: " + why);
    }

    @SuppressLint("MissingPermission")
    @Override
    public int onStartCommand(Intent i, int flags, int id) {
        if (i != null && "stop".equals(i.getAction())) { stop(this, "zastaveno"); return START_NOT_STICKY; }
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("trip", "Cesta na chatu", NotificationManager.IMPORTANCE_LOW));
        PendingIntent stopPi = PendingIntent.getService(this, 1, new Intent(this, Trip.class).setAction("stop"), PendingIntent.FLAG_IMMUTABLE);
        Notification n = new Notification.Builder(this, "trip")
                .setSmallIcon(R.drawable.ic_pin)
                .setContentTitle("🚗 Jedu na chatu")
                .setContentText("Hlídám příjezd – poloha každou minutu")
                .setOngoing(true)
                .addAction(new Notification.Action.Builder(null, "Zastavit", stopPi).build())
                .build();
        startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION);
        if (!Geo.perms(this)) { stop(this, "chybí oprávnění k poloze"); return START_NOT_STICKY; }
        t0 = Prefs.get(this).getLong("trip_t", System.currentTimeMillis());
        if (cb == null) {
            cb = new LocationCallback() {
                @Override public void onLocationResult(LocationResult r) { Location l = r.getLastLocation(); if (l != null) check(l); }
            };
            LocationRequest req = new LocationRequest.Builder(Priority.PRIORITY_BALANCED_POWER_ACCURACY, 60_000).setMinUpdateIntervalMillis(30_000).build();
            LocationServices.getFusedLocationProviderClient(this).requestLocationUpdates(req, cb, Looper.getMainLooper());
        }
        return START_STICKY;
    }

    private void check(Location l) {
        if (System.currentTimeMillis() - t0 > MAX_MS) { stop(this, "uplynuly 2 h"); return; }
        var p = Prefs.get(this);
        double lat = Double.longBitsToDouble(p.getLong("lat", 0)), lon = Double.longBitsToDouble(p.getLong("lon", 0));
        float[] d = new float[1];
        Location.distanceBetween(l.getLatitude(), l.getLongitude(), lat, lon, d);
        if (d[0] <= p.getFloat("r", 2000f)) {
            Prefs.log(this, "V okruhu (cesta) → posílám „prijezd“");
            new Thread(() -> {
                if (GeoReceiver.claim(this, "prijezd")) {
                    String err = SendJob.send(this, "prijezd");
                    if (err == null) Prefs.log(this, "„prijezd“ odesláno"); else SendJob.enqueue(this, "prijezd");
                }
            }).start();
            stop(this, "jsi v okruhu");
        }
    }

    @Override
    public void onDestroy() {
        if (cb != null) LocationServices.getFusedLocationProviderClient(this).removeLocationUpdates(cb);
        cb = null;
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent i) { return null; }
}
