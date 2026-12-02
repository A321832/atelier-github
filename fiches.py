"""Lecture et vérification des fiches de _membres/ (partagé par le vérificateur et le site)."""
import re
from pathlib import Path

DOSSIER = "_membres"
CHAMPS = ["nom", "pseudo", "filiere", "aime", "devise"]
OPTIONNELS = ["etoile"]
NOM_FICHIER = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)+\.md$")
PSEUDO = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
LONGUEUR_MAX = {"nom": 60, "filiere": 80, "devise": 140}


def lire(texte):
    """Renvoie (champs, erreurs) pour le contenu d'une fiche."""
    erreurs = []
    lignes = texte.lstrip("﻿").replace("\r\n", "\n").split("\n")
    if not lignes or lignes[0].strip() != "---":
        return {}, ["La première ligne doit être exactement ---"]
    try:
        fin = next(i for i in range(1, len(lignes)) if lignes[i].strip() == "---")
    except StopIteration:
        return {}, ["Il manque la deuxième ligne --- qui ferme la fiche"]

    champs = {}
    for n, ligne in enumerate(lignes[1:fin], start=2):
        if not ligne.strip():
            continue
        if ":" not in ligne:
            erreurs.append(f"Ligne {n} : il manque les deux-points, écris par exemple  nom: Awa Diallo")
            continue
        cle, valeur = ligne.split(":", 1)
        cle = cle.strip().lower()
        valeur = valeur.strip()
        if len(valeur) >= 2 and valeur[0] == valeur[-1] and valeur[0] in "\"'":
            valeur = valeur[1:-1].strip()
        if cle not in CHAMPS + OPTIONNELS:
            erreurs.append(f"Ligne {n} : champ inconnu « {cle} ». Champs attendus : {', '.join(CHAMPS)}")
            continue
        if cle in champs:
            erreurs.append(f"Ligne {n} : le champ « {cle} » apparaît deux fois")
            continue
        champs[cle] = valeur

    for cle in CHAMPS:
        if not champs.get(cle):
            erreurs.append(f"Le champ « {cle} » est absent ou vide")

    if champs.get("pseudo") and not PSEUDO.match(champs["pseudo"].lstrip("@")):
        erreurs.append(f"« {champs['pseudo']} » n'est pas un pseudo GitHub valide (lettres, chiffres et tirets)")
    elif champs.get("pseudo"):
        champs["pseudo"] = champs["pseudo"].lstrip("@")

    if champs.get("aime"):
        brut = champs["aime"]
        if not (brut.startswith("[") and brut.endswith("]")):
            erreurs.append("« aime » doit être entre crochets, par exemple  aime: [Python, football, manga]")
        else:
            elements = [e.strip().strip("\"'") for e in brut[1:-1].split(",") if e.strip()]
            if not 1 <= len(elements) <= 5:
                erreurs.append("« aime » doit contenir entre 1 et 5 éléments")
            elif any(len(e) > 30 for e in elements):
                erreurs.append("Chaque élément de « aime » doit faire 30 caractères au plus")
            champs["aime"] = elements

    for cle, maxi in LONGUEUR_MAX.items():
        if isinstance(champs.get(cle), str) and len(champs[cle]) > maxi:
            erreurs.append(f"« {cle} » est trop long ({len(champs[cle])} caractères, {maxi} au plus)")

    champs["etoile"] = champs.get("etoile", "").lower() in ("oui", "true", "yes", "1")
    return champs, erreurs


def verifier_chemin(chemin):
    """Erreurs liées au nom et à l'emplacement du fichier."""
    p = Path(chemin)
    if p.parent.as_posix() != DOSSIER:
        return [f"Le fichier doit être dans le dossier {DOSSIER}/ (reçu : {chemin})"]
    if not NOM_FICHIER.match(p.name):
        return [f"Nom de fichier « {p.name} » invalide : écris prenom-nom.md, en minuscules, sans accents ni espaces"]
    return []
