#!/usr/bin/env python3
"""Förhandsbilder för The Lipstick Web: ritar korten och skriver Open Graph-taggarna i sidorna.

Formgivning: Greve Malcolm, designspec-og-cards.md i hans ateljé (agent-studio/greve-malcolm/), 2026-12-05.
Byggt av Claude samma dag.

Kedjan (Lottens beslut 2026-12-05): ett inlägg visar sitt eget kort. Finns det inget, visar det sin kategoris kort,
och finns inte det heller, sajtens. Delningstjänster följer bara den adress som står i sidan, så kedjan avgörs här,
när skriptet körs, och skrivs in i varje sida.

Vad skriptet gör:
  1. Läser startsidan och de fem kategorisidorna och hittar varje inlägg i deras listor.
  2. Ritar de kort som saknas i og/ (1200 × 630, PNG): og-site.png, og-<kategori>.png och og-<inlägg>.png.
  3. Skriver taggarna mellan markörerna <!-- og --> och <!-- /og --> i varje sida som hör till kedjan.
     En sida som redan har egna og:image-taggar utan markörer lämnas orörd.

Kör efter ett nytt inlägg, från repots rot:
  uv run --with playwright==1.65.0 python og/bygg.py           ritar bara kort som saknas
  uv run --with playwright==1.65.0 python og/bygg.py --alla    ritar om alla kort (efter en ändrad rubrik)
  uv run --with playwright==1.65.0 python og/bygg.py --torrt   visar vad som skulle hända, skriver inget

I Claudes molnsession, där bara Chromium finns, ritas korten med --chromium i stället:
  PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers uv run --with playwright==1.63.0 python og/bygg.py --chromium
(Playwright-versionen ska vara densamma som den förinstallerade, annars hittar den inte webbläsaren.)

Ritningen sker i Firefox (Playwright 1.65 använder Firefox-bygget 1572 i ~/.cache/ms-playwright). Typsnitten tas från
datorn om Fraunces, Newsreader och IBM Plex Mono är installerade (på Nouvelle Musidora sedan 2026-12-05, i
~/.local/share/fonts/google-fonts/), annars från Google Fonts som på sajten. Skriptet ritar inget kort om Fraunces
inte är den som faktiskt används. Ctrl+C avbryter rent: varje fil skrivs först till en tillfällig fil och byts in
först när den är hel.

Datum: ett inlägg tar sitt datum ur listans <span class="date">. En svit i Apokryfer har ingen synlig datumrad, så
där står det i attributet data-datum på <li class="strand">.
"""
import argparse
import base64
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
OG = ROT / "og"
BAS = "https://truelipstick.github.io/"
SAJT = "💄 The Lipstick Web"

KATEGORIER = [  # mapp, nummer, namn som på startsidan
    ("vardagsobservationer", "01", "Vardagsobservationer"),
    ("handelser", "02", "Händelser"),
    ("samtal", "03", "Samtal"),
    ("redaktorsnoter", "04", "Redaktörsnoter"),
    ("apokryfer", "05", "Apokryfer"),
]

# Läppstiftsdraget ur startsidans masthead (index.html), samma bana.
DRAG = ('<svg class="drag" viewBox="0 0 300 22" fill="currentColor" aria-hidden="true">'
        '<path d="M3 13 C 55 5, 110 18, 165 9 C 215 1, 265 7, 297 14 L 297 17 '
        'C 250 11, 200 16, 150 19 C 95 22, 45 17, 3 18 Z"/></svg>')

# Kortet. En bild har ingen stilmall, så sajtens mörka tokens står här som värden (Malcolms § The Palette).
KORT = """<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8">
TYPSNITT
<style>
  :root { --paper:#160f1c; --ink:#f0e8f2; --mauve:#c4a8c0; --rouge:#e35d76;
          --display:'Fraunces', Georgia, serif; --body:'Newsreader', Georgia, serif;
          --mono:'IBM Plex Mono', ui-monospace, 'Courier New', monospace; }
  html, body { margin:0; width:1200px; height:630px; background:var(--paper); overflow:hidden; }
  /* Textkolumnen står i den mittersta kvadraten (x 300–900), vänsterställd inom den och centrerad i höjdled. Appar som visar en kvadratisk
     tumnagel klipper ut mitten, 630 × 630, och då ska överrad, rubrik och fot finnas där (Lottens beslut 2026-12-05;
     Malcolms spec hade vänstermarginalen vid x = 96). */
  .kort { width:1200px; height:630px; box-sizing:border-box; padding:40px 300px; display:flex; flex-direction:column; justify-content:center; }
  .topp { }
  .nummer { font:500 38px/1 var(--mono); letter-spacing:.06em; color:var(--ink); margin:0 0 12px; }
  .linje { width:72px; height:3px; background:var(--rouge); margin:0 0 18px; }
  .ogonbryn { font:400 25px/1.3 var(--mono); letter-spacing:.12em; text-transform:uppercase; color:var(--mauve); margin:0; }
  .drag { display:block; color:var(--rouge); margin:16px 0 0; }
  .sajt .drag { width:260px; height:19px; }
  .post .drag { width:220px; height:16px; }
  .rubrik { font-family:var(--display); color:var(--ink); margin:0; overflow-wrap:normal; hyphens:none; }
  .sajt .rubrik { font-weight:600; font-size:112px; line-height:1.0; letter-spacing:-.015em; margin-top:26px; }
  .kategori .rubrik { font-weight:500; font-size:100px; line-height:1.05; margin-top:22px; }
  .post .rubrik { font-weight:600; font-size:80px; line-height:1.06; margin-top:26px; }
  .under { font:italic 400 30px/1.25 var(--body); color:var(--mauve); margin:18px 0 0; }
  .fot { font:400 22px/1.35 var(--mono); color:var(--mauve); margin:40px 0 0; }
</style></head>
<body><div class="kort KLASS">
  <div class="topp">
    TOPP
    RUBRIK
    UNDER
  </div>
  <p class="fot">💄 The Lipstick Web<br>truelipstick.github.io</p>
</div>
<script>
  // Malcolms regler för rubriken: högst tre rader, annars 8 px mindre per extra rad, ned till 40 px. Kolumnen är
  // smal, så ett ord som inte ryms på bredden krymper rubriken också. Underraden får aldrig nå förbi y ≈ 500.
  window.passa = function () {
    const k = document.querySelector('.kort'), r = document.querySelector('.rubrik'), u = document.querySelector('.under');
    // Blocket (överrad, rubrik, underrad och fot) står centrerat i höjdled och får vara högst 550 px högt.
    const forStort = () => document.querySelector('.topp').getBoundingClientRect().height + 40
                           + document.querySelector('.fot').getBoundingClientRect().height > 550;
    const rader = el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight));
    const px = () => parseFloat(getComputedStyle(r).fontSize);
    const satt = v => { r.style.fontSize = v + 'px'; };
    const ryms = (min) => { while (r.scrollWidth > r.clientWidth + 1 && px() > min) satt(px() - 2); };
    if (k.classList.contains('sajt')) {
      ryms(64);                                               // sajtens namn på två rader, se kort_html
    }
    if (k.classList.contains('kategori')) {
      ryms(52);                                               // kategorinamnet är ett ord
      if (u && forStort()) u.style.fontSize = '26px';
      if (u && forStort()) u.remove();
    }
    if (k.classList.contains('post')) {
      ryms(48);
      while (rader(r) > 3 && px() > 48) satt(Math.max(48, px() - 8));
      ryms(48);
      if (rader(r) > 3) { const s = document.querySelector('.ogonbryn .andra'); if (s) s.remove(); }
      if (u && (rader(u) > 2 || forStort())) u.remove();
      while (forStort() && px() > 48) satt(px() - 4);
    }
    const sista = (u && u.isConnected) ? u : r;
    return { rader: rader(r), px: px(), botten: Math.round(sista.getBoundingClientRect().bottom),
             under: !!(u && u.isConnected) };
  };
</script>
</body></html>"""


def text(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()


def e(s):
    return html.escape(s, quote=True)


def las(p):
    return p.read_text(encoding="utf-8")


def skriv_hel(p, data):
    """Skriver till en tillfällig fil bredvid och byter in den när den är hel (tål Ctrl+C)."""
    tmp = p.with_name(p.name + ".tmp")
    if isinstance(data, bytes):
        tmp.write_bytes(data)
    else:
        tmp.write_text(data, encoding="utf-8")
    os.replace(tmp, p)


def hitta_sidor():
    """Startsidan, kategorisidorna och inläggen i deras listor, med det korten och taggarna behöver."""
    start = las(ROT / "index.html")
    ogonbryn = text(re.search(r'class="eyebrow">(.*?)</p>', start, re.S).group(1))
    beskr = {}
    for mapp, _, _ in KATEGORIER:
        m = re.search(r'<a href="' + mapp + r'/">.*?<p>(.*?)</p>', start, re.S)
        beskr[mapp] = text(m.group(1))
    sidor = [dict(fil="index.html", url=BAS, typ="website", kort="site", rubrik=SAJT,
                  ogonbryn=ogonbryn, beskrivning=None)]
    for mapp, nr, namn in KATEGORIER:
        sidor.append(dict(fil=f"{mapp}/index.html", url=f"{BAS}{mapp}/", typ="website", kort=mapp, kat=(mapp, nr, namn),
                          rubrik=namn, ogonbryn=f"Kategori {nr} · {ogonbryn.split('·')[0].strip()}", beskrivning=beskr[mapp]))
        lista = las(ROT / mapp / "index.html")
        poster = re.findall(r'<li class="(?:entry|strand)"([^>]*)>(.*?)</li>', lista, re.S)
        for attr, p in poster:
            a = re.search(r'<a href="([^"]+)">', p)
            href = a.group(1)
            fil = f"{mapp}/{href}" + ("index.html" if href.endswith("/") else "")
            rub = re.search(r'<h[23]>(?:<a [^>]*>)?(.*?)(?:</a>)?</h[23]>', p, re.S)
            dat = (re.search(r'class="date">\s*(\d{4}-\d{2}-\d{2})', p)
                   or re.search(r'data-datum="(\d{4}-\d{2}-\d{2})"', attr))
            blurb = re.search(r"<p>(.*?)</p>", p, re.S)
            stam = Path(href.rstrip("/")).stem
            sidor.append(dict(fil=fil, url=BAS + fil.removesuffix("index.html"), typ="article", kort=stam, kat=(mapp, nr, namn),
                              rubrik=text(rub.group(1)), datum=dat.group(1) if dat else None,
                              beskrivning=text(blurb.group(1)) if blurb else None))
    stammar = [s["kort"] for s in sidor]
    dubbletter = {k for k in stammar if stammar.count(k) > 1}
    if dubbletter:
        sys.exit(f"Två sidor skulle få samma kort: {', '.join(sorted(dubbletter))}. Byt filnamn på den ena.")
    return sidor


def rubrik_html(s):
    """Sajtens namn bryts efter "The", så att "Lipstick Web" får hela bredden i den smala kolumnen."""
    if s["kort"] == "site":
        return "💄 The<br>Lipstick&nbsp;Web"
    return e(s["rubrik"])


def kort_html(s):
    if s["kort"] == "site":
        klass = "sajt"
        topp = f'<p class="ogonbryn">{e(s["ogonbryn"])}</p>{DRAG}'
        under = ""
    elif s["typ"] == "website":
        klass = "kategori"
        topp = f'<p class="nummer">{s["kat"][1]}</p><div class="linje"></div><p class="ogonbryn">{e(s["ogonbryn"])}</p>'
        under = f'<p class="under">{e(s["beskrivning"])}</p>'
    else:
        klass = "post"
        bryn = e(s["kat"][2]) + (f'<span class="andra"> · {s["datum"]}</span>' if s.get("datum") else "")
        topp = f'<p class="ogonbryn">{bryn}</p>{DRAG}'
        under = f'<p class="under">{e(s["beskrivning"])}</p>' if s.get("beskrivning") else ""
    return (KORT.replace("TYPSNITT", typsnitt_css()).replace("KLASS", klass).replace("TOPP", topp)
            .replace("RUBRIK", f'<h1 class="rubrik">{rubrik_html(s)}</h1>').replace("UNDER", under))


GOOGLE = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600'
          '&family=Newsreader:ital,opsz,wght@1,6..72,400&family=IBM+Plex+Mono:wght@400;500&display=block">')
_css = None


def typsnittsfil(monster, namn):
    """Filen fontconfig väljer för mönstret, men bara om det verkligen är det typsnittet och inte en ersättare."""
    if not shutil.which("fc-match"):
        return None
    f = subprocess.run(["fc-match", "-f", "%{file}", monster], capture_output=True, text=True).stdout.strip()
    return Path(f) if f and namn in Path(f).name and Path(f).is_file() else None


def typsnitt_css():
    """Typsnitten för kortet. Är Fraunces och Newsreader installerade bäddas filerna in med @font-face, så att
    Firefox använder dem som variabla webbtypsnitt med vikt- och storleksaxlar (ett installerat variabelt typsnitt
    ritas annars bara i sin grundvikt). Annars hämtas de från Google Fonts. IBM Plex Mono tas från datorn om det finns."""
    global _css
    if _css is None:
        fr = typsnittsfil("Fraunces:style=Regular", "Fraunces")
        ni = typsnittsfil("Newsreader:style=Italic", "Newsreader-Italic")
        mono = typsnittsfil("IBM Plex Mono", "IBMPlexMono") or typsnittsfil("IBM Plex Mono", "Plex")
        if fr and ni and mono:
            def ff(familj, fil, stil, vikt):
                data = base64.b64encode(fil.read_bytes()).decode("ascii")
                return (f"@font-face{{font-family:'{familj}';src:url(data:font/ttf;base64,{data}) format('truetype');"
                        f"font-style:{stil};font-weight:{vikt};}}")
            _css = "<style>" + ff("Fraunces", fr, "normal", "100 900") + ff("Newsreader", ni, "italic", "200 800") + "</style>"
        else:
            _css = GOOGLE
    return _css


def dold(s):
    """Sidan ber sökmotorer att inte ta med den (noindex). Den ska inte heller få ett delningskort."""
    return re.search(r'<meta name="robots" content="[^"]*noindex', las(ROT / s["fil"])) is not None


def egna_taggar(s):
    """Sidan har handgjorda og-taggar (utan markörer). Den får varken kort eller taggar härifrån."""
    t = las(ROT / s["fil"])
    return 'property="og:image"' in t and "<!-- og:" not in t


def rita(sidor, alla, torrt, chromium=False):
    att_rita = [s for s in sidor if not egna_taggar(s) and not dold(s)
                and (alla or not (OG / f"og-{s['kort']}.png").exists())]
    if not att_rita:
        print("Alla kort finns redan.")
        return
    if torrt:
        for s in att_rita:
            print("skulle rita", f"og/og-{s['kort']}.png")
        return
    from playwright.sync_api import sync_playwright  # bara när något ska ritas
    with sync_playwright() as pw:
        b = (pw.chromium if chromium else pw.firefox).launch()
        try:
            sida = b.new_page(viewport={"width": 1200, "height": 630})
            for s in att_rita:
                sida.set_content(kort_html(s), wait_until="networkidle")
                sida.evaluate("document.fonts.ready")
                # Används Fraunces verkligen? Samma text mäts med Fraunces och med reservtypsnittet; är bredden
                # densamma föll rubriken tillbaka. (document.fonts.check svarar ja för saknade systemtypsnitt.)
                ar_fraunces = sida.evaluate("""() => { const c = document.createElement('canvas').getContext('2d');
                    const w = f => { c.font = f; return c.measureText('The Lipstick Web Händelser').width; };
                    return Math.abs(w("600 40px 'Fraunces', monospace") - w('600 40px monospace')) > 1; }""")
                if not ar_fraunces:
                    sys.exit("Fraunces användes inte. Utan den saknar kortet sitt ansikte (Malcolms § Verification).")
                matt = sida.evaluate("passa()")
                png = sida.screenshot(type="png", clip={"x": 0, "y": 0, "width": 1200, "height": 630})
                skriv_hel(OG / f"og-{s['kort']}.png", png)
                tappad = s["typ"] == "article" and s.get("beskrivning") and not matt["under"]
                print(f"ritade og/og-{s['kort']}.png  rubrik {matt['px']:.0f} px, {matt['rader']} rad(er)"
                      + (", underraden fick inte plats" if tappad else ""))
        finally:
            b.close()


def bild_for(s):
    """Kedjan: eget kort, annars kategorins, annars sajtens."""
    for namn in [s["kort"], s.get("kat", ("site",))[0], "site"]:
        if (OG / f"og-{namn}.png").exists():
            return f"{BAS}og/og-{namn}.png"
    return None


def taggar(s, bild):
    rader = [
        "<!-- og: skrivs av og/bygg.py, ändra inte för hand -->",
        f'<meta property="og:type" content="{s["typ"]}">',
        '<meta property="og:locale" content="sv_SE">',
        f'<meta property="og:site_name" content="{e(SAJT)}">',
        f'<meta property="og:title" content="{e(s["rubrik"])}">',
    ]
    beskr = s.get("beskrivning")
    if not beskr:  # startsidan har ingen rad i en lista; då gäller sidans egen beskrivning
        m = re.search(r'<meta name="description" content="([^"]*)"', las(ROT / s["fil"]))
        beskr = html.unescape(m.group(1)) if m else None
    if beskr:
        rader.append(f'<meta property="og:description" content="{e(beskr)}">')
    alt = "Förhandsbild för " + SAJT if s["kort"] == "site" else "Förhandsbild: " + s["rubrik"] + " på " + SAJT
    rader += [
        f'<meta property="og:url" content="{s["url"]}">',
        f'<meta property="og:image" content="{bild}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{e(alt)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        "<!-- /og -->",
    ]
    return "\n".join("  " + r for r in rader)


def skriv_taggar(sidor, torrt):
    for s in sidor:
        p = ROT / s["fil"]
        t = las(p)
        if egna_taggar(s):
            print(f"lämnar {s['fil']} orörd: den har egna og-taggar")
            continue
        if dold(s):
            ny = re.sub(r"\n  <!-- og:.*?<!-- /og -->", "", t, count=1, flags=re.S)
            if ny != t:
                print(("skulle ta bort" if torrt else "tog bort"), f"taggarna i {s['fil']}: sidan är noindex")
                if not torrt:
                    skriv_hel(p, ny)
            else:
                print(f"hoppar över {s['fil']}: sidan är noindex")
            continue
        bild = bild_for(s)
        if not bild:
            continue
        block = taggar(s, bild)
        if "<!-- og:" in t:
            ny = re.sub(r"  <!-- og:.*?<!-- /og -->", lambda _m: block, t, count=1, flags=re.S)
        elif 'property="og:image"' in t:
            print(f"lämnar {s['fil']} orörd: den har egna og-taggar")
            continue
        else:
            m = re.search(r'\n(\s*)<link rel="stylesheet"', t)
            if not m:
                print(f"hoppar över {s['fil']}: hittar ingen stilmallsrad att sätta taggarna före")
                continue
            ny = t[:m.start()] + "\n" + block + t[m.start():]
        if ny != t:
            print(("skulle skriva" if torrt else "skrev"), f"taggar i {s['fil']} → {bild.removeprefix(BAS)}")
            if not torrt:
                skriv_hel(p, ny)


def main():
    ap = argparse.ArgumentParser(description="Förhandsbilder för The Lipstick Web.")
    ap.add_argument("--alla", action="store_true", help="rita om alla kort, inte bara de som saknas")
    ap.add_argument("--torrt", action="store_true", help="visa vad som skulle hända, skriv inget")
    ap.add_argument("--chromium", action="store_true", help="rita i Chromium i stället för Firefox (molnsessionen)")
    a = ap.parse_args()
    OG.mkdir(exist_ok=True)
    sidor = hitta_sidor()
    try:
        rita(sidor, a.alla, a.torrt, a.chromium)
        skriv_taggar(sidor, a.torrt)
    except KeyboardInterrupt:
        print("\nAvbrutet. Det som hann bli klart är sparat; inget är halvskrivet.")
        sys.exit(130)


if __name__ == "__main__":
    main()
