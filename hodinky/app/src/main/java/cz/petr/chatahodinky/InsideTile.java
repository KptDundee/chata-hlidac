package cz.petr.chatahodinky;

/** 1.15 (Petr: „udělat na hodinkách i tu druhou animaci – na kartě Spotřeba dnes“): dlaždice „Chata – uvnitř“ – schéma
 *  V chatě (zdroje, toky, místnosti, světla, teploty), kreslí ho hlídač stejně jako obrázek chaty (ntfy <téma>-vnitrek). */
public class InsideTile extends SceneTile {
    @Override
    String key() { return "in"; }

    @Override
    String title() { return "Chata uvnitř"; }
}
