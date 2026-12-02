"""Vérifie les fiches d'une Pull Request.

Usage :
  python verifier_fiches.py                         vérifie toutes les fiches du dépôt
  python verifier_fiches.py RACINE FICHIERS.tsv     vérifie seulement les fichiers modifiés
                                                    (lignes « statut<TAB>chemin », lues depuis RACINE)
"""
import os
import sys
from pathlib import Path

from fiches import DOSSIER, lire, verifier_chemin


def annoter(chemin, message):
    print(f"::error file={chemin}::{message}")


def main():
    if len(sys.argv) == 3:
        racine = Path(sys.argv[1])
        changements = [l.split("\t", 1) for l in Path(sys.argv[2]).read_text(encoding="utf-8").splitlines() if l.strip()]
    else:
        racine = Path(__file__).parent
        changements = [("added", f.relative_to(racine).as_posix()) for f in sorted((racine / DOSSIER).glob("*.md"))]

    problemes = {}
    fiches_ok = []
    for statut, chemin in changements:
        erreurs = []
        if statut == "removed":
            erreurs.append("Ta Pull Request supprime ce fichier. Ajoute seulement ta propre fiche.")
        else:
            erreurs += verifier_chemin(chemin)
            if not erreurs and (racine / chemin).is_symlink():
                erreurs.append("La fiche doit être un vrai fichier, pas un lien")
            if not erreurs:
                _, erreurs = lire((racine / chemin).read_text(encoding="utf-8"))
        if erreurs:
            problemes[chemin] = erreurs
        else:
            fiches_ok.append(chemin)

    lignes = []
    if not changements:
        lignes.append("Aucun fichier modifié.")
    for chemin in fiches_ok:
        lignes.append(f"OK  {chemin}")
    for chemin, erreurs in problemes.items():
        lignes.append(f"A CORRIGER  {chemin}")
        for e in erreurs:
            lignes.append(f"    - {e}")
            annoter(chemin, e)

    print("\n".join(lignes))
    resume = os.environ.get("GITHUB_STEP_SUMMARY")
    if resume:
        with open(resume, "a", encoding="utf-8") as f:
            titre = "## Fiche valide, prête à merger" if not problemes else "## Fiche à corriger"
            f.write(titre + "\n\n```\n" + "\n".join(lignes) + "\n```\n")
            if problemes:
                f.write("\nCorrige ta fiche dans ton fork : la vérification se relance toute seule à chaque commit.\n")
    sys.exit(1 if problemes else 0)


if __name__ == "__main__":
    main()
