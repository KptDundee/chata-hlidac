package cz.petr.chatapoloha;

import android.annotation.SuppressLint;
import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;

import com.google.android.gms.location.LocationServices;

/** 1.2 (Petr: „dá se na obrázku ukázat, jestli Chata poloha skutečně zjišťuje polohu?“): jednou za hodinu pošle do
 *  <topic>-geohb „zije|stáří poslední polohy v min|hlídání 1/0“. Nová poloha se nezjišťuje (nestojí baterii) – jen se
 *  řekne, jak stará je poslední poloha, kterou telefon zná. Hlídač to ukáže v obrázku (📍). Flip tohle téma neodebírá. */
public class Beat extends JobService {
    static final int ID = 7;

    static void schedule(Context c) {
        JobInfo ji = new JobInfo.Builder(ID, new ComponentName(c, Beat.class))
                .setPeriodic(60 * 60 * 1000L)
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
        LocationServices.getFusedLocationProviderClient(c).getLastLocation().addOnCompleteListener(t -> {
            final long age = t.isSuccessful() && t.getResult() != null ? Math.max(0, (System.currentTimeMillis() - t.getResult().getTime()) / 60000) : -1;
            final String msg = "zije|" + age + "|" + (Prefs.get(c).getBoolean("on", false) ? 1 : 0) + "|" + (Trip.running(c) ? 1 : 0);
            new Thread(() -> {
                String err = SendJob.send(c, msg, "-geohb");
                Prefs.get(c).edit().putLong("beat_t", System.currentTimeMillis()).putLong("beat_age", age).apply();
                if (err != null) Prefs.log(c, "Hlášení „žiju“ se nepodařilo: " + err);
                if (done != null) done.run();
            }, "beat").start();
        });
    }

    @Override
    public boolean onStartJob(JobParameters p) {
        beat(this, () -> jobFinished(p, false));
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters p) { return true; }
}
