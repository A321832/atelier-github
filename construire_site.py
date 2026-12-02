"""Construit _site/index.html à partir des fiches de _membres/."""
import html
import json
import subprocess
from pathlib import Path

from fiches import DOSSIER, lire, verifier_chemin

RACINE = Path(__file__).parent
SORTIE = RACINE / "_site"


def date_arrivee(chemin):
    """Horodatage du commit qui a ajouté la fiche (0 si inconnu)."""
    try:
        sortie = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=%ct", "--", chemin.as_posix()],
            cwd=RACINE, capture_output=True, text=True, check=True,
        ).stdout.split()
        return int(sortie[-1]) if sortie else 0
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return 0


def membres():
    liste = []
    for f in sorted((RACINE / DOSSIER).glob("*.md")):
        rel = f.relative_to(RACINE)
        champs, erreurs = lire(f.read_text(encoding="utf-8"))
        erreurs += verifier_chemin(rel.as_posix())
        if erreurs:
            print(f"ignorée : {rel} ({erreurs[0]})")
            continue
        champs["arrivee"] = date_arrivee(rel)
        liste.append(champs)
    liste.sort(key=lambda m: (-m["arrivee"], m["nom"].lower()))
    return liste


def carte(m):
    e = html.escape
    pseudo = e(m["pseudo"])
    initiales = e("".join(mot[0] for mot in m["nom"].split()[:2]).upper())
    tags = "".join(f"<li>{e(t)}</li>" for t in m["aime"])
    etoile = '<span class="etoile" title="Parmi les 3 premières PR mergées">★</span>' if m["etoile"] else ""
    return f"""
    <article class="carte">
      {etoile}
      <div class="avatar" data-initiales="{initiales}">
        <img src="https://github.com/{pseudo}.png?size=200" alt="Photo de profil de {e(m['nom'])}" loading="lazy"
             onerror="this.remove()">
      </div>
      <h2>{e(m['nom'])}</h2>
      <p class="filiere">{e(m['filiere'])}</p>
      <ul class="tags">{tags}</ul>
      <p class="devise">« {e(m['devise'])} »</p>
      <a class="profil" href="https://github.com/{pseudo}">@{pseudo}</a>
    </article>"""


GABARIT = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Les membres du Club-UIR17</title>
<style>
  :root {{ --nuit:#0d1117; --texte:#1f2328; --gris:#59636e; --fond:#f6f8fa; --vert:#1f883d; --violet:#8250df; --bord:#d0d7de; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:"Segoe UI", system-ui, -apple-system, sans-serif; color:var(--texte); background:#fff; }}
  header {{ background:var(--nuit); color:#fff; padding:48px 6vw 40px; }}
  header p.surtitre {{ margin:0 0 8px; color:#7ee787; font:600 15px/1.4 Consolas, monospace; }}
  header h1 {{ margin:0; font-size:clamp(32px, 5vw, 56px); line-height:1.1; }}
  header .compteur {{ margin-top:18px; display:flex; align-items:baseline; gap:12px; color:#8b949e; font-size:18px; }}
  header .compteur strong {{ color:#fff; font-size:44px; }}
  main {{ padding:40px 6vw 64px; display:grid; gap:24px; grid-template-columns:repeat(auto-fill, minmax(230px, 1fr)); }}
  .carte {{ position:relative; background:var(--fond); border-radius:16px; padding:28px 22px 22px; text-align:center;
           animation:arrivee .6s ease-out both; }}
  .carte:first-child {{ outline:3px solid var(--vert); }}
  @keyframes arrivee {{ from {{ opacity:0; transform:translateY(12px); }} to {{ opacity:1; transform:none; }} }}
  .avatar {{ position:relative; width:96px; height:96px; margin:0 auto 14px; border-radius:50%; background:var(--violet);
            display:grid; place-items:center; overflow:hidden; }}
  .avatar::before {{ content:attr(data-initiales); color:#fff; font-size:32px; font-weight:700; }}
  .avatar img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
  .carte h2 {{ margin:0; font-size:20px; }}
  .filiere {{ margin:4px 0 12px; color:var(--gris); font-size:14px; }}
  .tags {{ list-style:none; margin:0 0 14px; padding:0; display:flex; flex-wrap:wrap; gap:6px; justify-content:center; }}
  .tags li {{ background:#dafbe1; color:#116329; border-radius:999px; padding:3px 10px; font-size:13px; font-weight:600; }}
  .devise {{ margin:0 0 14px; font-style:italic; color:var(--texte); font-size:15px; }}
  .profil {{ color:var(--violet); font:600 13px Consolas, monospace; text-decoration:none; }}
  .etoile {{ position:absolute; top:12px; right:14px; color:#bf8700; font-size:24px; }}
  .vide {{ grid-column:1/-1; text-align:center; color:var(--gris); font-size:20px; padding:60px 0; }}
  footer {{ padding:0 6vw 40px; color:var(--gris); font-size:14px; }}
  footer a {{ color:var(--violet); }}
</style>
</head>
<body>
<header>
  <p class="surtitre">Atelier GitHub · Ton premier Pull Request en direct</p>
  <h1>Les membres du Club-UIR17</h1>
  <div class="compteur"><strong id="compte">{nombre}</strong> {libelle}</div>
</header>
<main id="grille">{cartes}</main>
<footer>Chaque fiche est arrivée par une Pull Request. Ajoute la tienne : <a href="{depot}">{depot}</a></footer>
<script>
  // Mode projection : ?live recharge la grille dès qu'une nouvelle fiche est publiée.
  if (new URLSearchParams(location.search).has("live")) {{
    setInterval(async () => {{
      try {{
        const r = await fetch(location.pathname + "?v=" + Date.now(), {{ cache: "no-store" }});
        const doc = new DOMParser().parseFromString(await r.text(), "text/html");
        const n = doc.getElementById("compte");
        if (n && n.textContent !== document.getElementById("compte").textContent) {{
          document.querySelector("header").replaceWith(doc.querySelector("header"));
          document.getElementById("grille").replaceWith(doc.getElementById("grille"));
        }}
      }} catch (e) {{}}
    }}, 15000);
  }}
</script>
</body>
</html>
"""


def main():
    liste = membres()
    n = len(liste)
    cartes = "".join(carte(m) for m in liste) or '<p class="vide">Aucune fiche pour l\'instant. La première, ce sera peut-être la tienne.</p>'
    depot = html.escape(json.loads((RACINE / "site.json").read_text(encoding="utf-8"))["depot"])
    page = GABARIT.format(nombre=n, libelle="membre" if n < 2 else "membres", cartes=cartes, depot=depot)
    SORTIE.mkdir(exist_ok=True)
    (SORTIE / "index.html").write_text(page, encoding="utf-8")
    print(f"{n} fiche(s) publiée(s) dans {SORTIE / 'index.html'}")


if __name__ == "__main__":
    main()
