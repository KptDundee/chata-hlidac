"""6.333 (Petr: „animaci chaty i do hodinek – varianta A“): obrázek chaty pro dlaždici na hodinkách.

Běží v GitHub Actions hned po hlídači (samostatný krok, chyba tady hlídání nijak neovlivní):
1. vezme data, která hlídač právě uložil (nešifrovaná kopie jen v dočasné složce běhu, nikam se nenahrává),
2. otevře stránku web/index.html v Chrome bez okna a nakreslí stejný obrázek chaty jako super stránka
   (jediný zdroj kresby – co se změní na webu, změní se i na hodinkách),
3. zmenší ho na JPEG a pošle jako přílohu do ntfy <téma>-obrazek; hodinky si ho stáhnou.
ntfy přílohy drží 3 hodiny, hodinky si poslední obrázek pamatují samy.
"""
import json, os, shutil, subprocess, sys, tempfile, time, urllib.request

W, H = 400, 400          # 6.335: kulatý obrázek pro hodinky (watchScene na webu)
OUT_W = 400               # šířka JPEGu pro hodinky


def main():
    src = os.path.join(os.environ.get("RUNNER_TEMP", tempfile.gettempdir()), "chata_scene.json")
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    if not os.path.exists(src):
        print("Obrázek pro hodinky: hlídač neuložil data – přeskočeno"); return
    if not topic:
        print("Obrázek pro hodinky: chybí téma ntfy – přeskočeno"); return
    data = open(src, encoding="utf-8").read()
    os.remove(src)                                   # nešifrovaná data nenechávat ležet ani v dočasné složce
    # 6.350: dva obrázky – obrázek chaty (-obrazek) a schéma V chatě z karty Spotřeba dnes (-vnitrek)
    for fn, suf, nm in (("watchScene", "obrazek", "chata"), ("watchInside", "vnitrek", "uvnitr")):
        try:
            render(data, topic, fn, suf, nm)
        except Exception as e:
            print(f"Obrázek pro hodinky ({suf}) selhal:", type(e).__name__, str(e)[:200])


def render(data, topic, fn, suf, nm):
    tmp = tempfile.mkdtemp()
    try:
        page = open("web/index.html", encoding="utf-8").read()
        inj = ("<script>window.WATCH_DATA=" + data.replace("<", "\\u003c") + ";"
               "window.addEventListener('load',()=>setTimeout(()=>{try{DATA=WATCH_DATA;"
               f"document.body.innerHTML={fn}(DATA);"
               "document.body.style.cssText='margin:0;background:#000;overflow:hidden';document.title='OK';"
               "}catch(e){document.title='ERR '+e.message;}},300));</script>")
        page = page.replace("</body>", inj + "</body>", 1) if "</body>" in page else page + inj
        open(os.path.join(tmp, "index.html"), "w", encoding="utf-8").write(page)
        png = os.path.join(tmp, "scene.png")
        chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
        if not chrome:
            print("Obrázek pro hodinky: Chrome nenalezen – přeskočeno"); return
        r = subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                            "--no-first-run", "--mute-audio", f"--window-size={W},{H}", "--force-device-scale-factor=2",
                            "--virtual-time-budget=4000", f"--screenshot={png}", "file://" + os.path.join(tmp, "index.html")],
                           capture_output=True, text=True, timeout=60)
        if not os.path.exists(png):
            print(f"Obrázek pro hodinky ({suf}): Chrome nic nenakreslil:", (r.stderr or "")[-300:]); return
        from PIL import Image
        im = Image.open(png).convert("RGB")
        im = im.resize((OUT_W, round(OUT_W * im.height / im.width)), Image.LANCZOS)
        jpg = os.path.join(tmp, nm + ".jpg")
        im.save(jpg, "JPEG", quality=82, optimize=True)
        body = open(jpg, "rb").read()
        req = urllib.request.Request(f"https://ntfy.sh/{topic}-{suf}", data=body, method="PUT",
                                     headers={"Filename": nm + ".jpg", "Priority": "1", "Title": "chata",
                                              "X-Tags": str(int(time.time()))})
        urllib.request.urlopen(req, timeout=20).read()
        print(f"Obrázek pro hodinky ({suf}): {im.width}×{im.height} px, {len(body)//1024} kB → ntfy")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Obrázek pro hodinky selhal:", type(e).__name__, str(e)[:200])
    sys.exit(0)
