package cz.petr.chatapoloha;

import android.annotation.SuppressLint;
import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;

import android.content.SharedPreferences;
import android.location.Location;

import com.google.android.gms.location.LocationServices;
import com.google.android.gms.location.Priority;

/** 1.2 (Petr: „dá se na obrázku ukázat, jestli Chata poloha skutečně zjišťuje polohu?“): hlášení do <topic>-geohb
 *  „zije|stáří polohy v min|hlídání 1/0|cesta 1/0|v okruhu 1/0/-1“. Flip tohle téma neodebírá.
 *  1.4 (Petr 21. 12.: Android neohlásil odjezd, hlídač si myslel, že jsem na chatě – „chci, aby byla poloha určená; pokud
 *  není, platí kalendář“; „b“ = každých 15 min): každých 15 min zjistí AKTUÁLNÍ polohu (úsporně – Wi‑Fi a vysílače,
 *  GPS jen když to jinak nejde) a pošle, jestli je telefon v okruhu kolem chaty. Když se poloha zjistit nepodaří,
 *  vezme poslední známou (stáří řekne). Hlídač bere polohu do 25 min jako známou, jinak kalendář. */
public class Beat extends JobService {
    static final int ID = 7;

    static void schedule(Context c) {
        JobInfo ji = new JobInfo.Builder(ID, new ComponentName(c, Beat.class))
                .setPeriodic(15 * 60 * 1000L)                  // 1.4: každých 15 min (nejčastěji, co Android na pozadí dovolí)
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setPersisted(true)
                .build();
        c.getSystemService(JobScheduler.class).schedule(ji);
    }

    static void cancel(Context c) { c.getSystemService(JobScheduler.class).cancel(ID); }

    /** Pošle „zije“ hned (volat mimo hlavní vlákno není nutné – posílá ve vlastním vlákně). */
    @SuppressLint("MissingPermission")
    static void beat(Context c, Runnable done) {
        if (!Geo.perms(c)) { new Thread(() -> { SendJob.send(c, "zije|-1|0", "-geohb"); if (done != null) done.run(); }).start(); return; }
        com.google.android.gms.location.FusedLocationProviderClient fc = LocationServices.getFusedLocationProviderClient(c);
        // 1.4: aktuální poloha (úsporně); když ji telefon nezjistí, poslední známá
        fc.getCurrentLocation(Priority.PRIORITY_BALANCED_POWER_ACCURACY, null).addOnCompleteListener(t -> {
            if (t.isSuccessful() && t.getResult() != null) { send(c, t.getResult(), done); return; }
            fc.getLastLocation().addOnCompleteListener(t2 -> send(c, t2.isSuccessful() ? t2.getResult() : null, done));
        });
    }

    /** 1.4: „zije|stáří|hlídání|cesta|v okruhu“ – v okruhu: 1 = ano, 0 = ne, -1 = nevím (bez polohy / bez nastavení chaty). */
    private static void send(Context c, Location loc, Runnable done) {
        SharedPreferences p = Prefs.get(c);
        final long age = loc != null ? Math.max(0, (System.currentTimeMillis() - loc.getTime()) / 60000) : -1;
        double lat = Double.longBitsToDouble(p.getLong("lat", Double.doubleToLongBits(Double.NaN)));
        double lon = Double.longBitsToDouble(p.getLong("lon", Double.doubleToLongBits(Double.NaN)));
        float r = p.getFloat("r", 2000f);
        int in = -1;
        if (loc != null && !Double.isNaN(lat) && !Double.isNaN(lon)) {
            float[] d = new float[1];
            Location.distanceBetween(loc.getLatitude(), loc.getLongitude(), lat, lon, d);
            in = d[0] <= r ? 1 : 0;
        }
        final String msg = "zije|" + age + "|" + (p.getBoolean("on", false) ? 1 : 0) + "|" + (Trip.running(c) ? 1 : 0) + "|" + in;
        new Thread(() -> {
            String err = SendJob.send(c, msg, "-geohb");
            p.edit().putLong("beat_t", System.currentTimeMillis()).putLong("beat_age", age).apply();
            if (err != null) Prefs.log(c, "Hlášení „žiju“ se nepodařilo: " + err);
            if (done != null) done.run();
        }, "beat").start();
    }

    @Override
    public boolean onStartJob(JobParameters p) {
        beat(this, () -> jobFinished(p, false));
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters p) { return true; }
}
