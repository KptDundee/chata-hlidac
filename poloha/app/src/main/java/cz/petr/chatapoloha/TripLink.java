package cz.petr.chatapoloha;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.widget.Toast;

/** 1.3 (Petr: „spustit režim cesty přímo z aplikace Chata“): web hlídače otevře odkaz chatapoloha://trip (nebo …://stop) –
 *  tahle neviditelná obrazovka zapne / vypne režim cesty a hned se zavře (vrátí tě zpátky do webu). */
public class TripLink extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        Uri u = getIntent() != null ? getIntent().getData() : null;
        String what = u != null ? String.valueOf(u.getHost()) : "";
        if ("stop".equals(what)) {
            Trip.stop(this, "zastaveno z webu");
            Toast.makeText(this, "Režim cesty vypnut", Toast.LENGTH_SHORT).show();
        } else if (!Geo.perms(this)) {
            Toast.makeText(this, "⚠️ Chata poloha nemá polohu „Povolit vždy“ – otevři ji a klepni na Uložit a zapnout", Toast.LENGTH_LONG).show();
        } else {
            Trip.start(this);
            Toast.makeText(this, "🚗 Režim cesty zapnut – hlídám příjezd", Toast.LENGTH_SHORT).show();
        }
        finish();
    }
}
