package cz.petr.chatapoloha;

import android.app.job.JobInfo;
import android.app.job.JobParameters;
import android.app.job.JobScheduler;
import android.app.job.JobService;
import android.content.ComponentName;
import android.content.Context;
import android.os.PersistableBundle;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

/** Odeslání zprávy do ntfy. Jako úloha systému: když není signál, Android ji pošle, až bude internet (a zopakuje při chybě). */
public class SendJob extends JobService {
    static void enqueue(Context c, String msg) {
        PersistableBundle b = new PersistableBundle();
        b.putString("m", msg);
        JobInfo ji = new JobInfo.Builder(msg.equals("prijezd") ? 1 : 2, new ComponentName(c, SendJob.class))
                .setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
                .setBackoffCriteria(30_000, JobInfo.BACKOFF_POLICY_LINEAR)
                .setPersisted(true)
                .setExtras(b)
                .build();
        c.getSystemService(JobScheduler.class).schedule(ji);
    }

    /** Vrací null = odesláno, jinak popis chyby. Volat mimo hlavní vlákno. */
    static String send(Context c, String msg) { return send(c, msg, "-geo"); }

    /** 1.2: i do jiného tématu (-geohb = hlášení „žiju“ a „cesta“, které Flip neodebírá). */
    static String send(Context c, String msg, String suffix) {
        String topic = Prefs.topic(c);
        if (topic.isEmpty()) return "chybí ntfy topic";
        try {
            HttpURLConnection h = (HttpURLConnection) new URL("https://ntfy.sh/" + topic + suffix).openConnection();
            h.setConnectTimeout(8_000);
            h.setReadTimeout(8_000);
            h.setRequestMethod("POST");
            h.setDoOutput(true);
            h.setRequestProperty("Content-Type", "text/plain; charset=utf-8");
            try (OutputStream o = h.getOutputStream()) { o.write(msg.getBytes(StandardCharsets.UTF_8)); }
            int code = h.getResponseCode();
            h.disconnect();
            return code == 200 ? null : "ntfy odpověděl " + code;
        } catch (Exception e) {
            return e.getClass().getSimpleName() + ": " + e.getMessage();
        }
    }

    @Override
    public boolean onStartJob(JobParameters p) {
        String msg = p.getExtras().getString("m", "");
        new Thread(() -> {
            String err = send(this, msg);
            Prefs.log(this, err == null ? "„" + msg + "“ odesláno" : "„" + msg + "“ se nepodařilo odeslat (" + err + ") – zkusím znovu");
            jobFinished(p, err != null);
        }, "send").start();
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters p) { return true; }
}
