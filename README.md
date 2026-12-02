# Atelier GitHub : ton premier Pull Request en direct

Le site des membres du Club-UIR17. Chaque fiche arrive par une Pull Request, et le site se met à jour tout seul après chaque merge.

## Ajouter ta fiche, depuis le navigateur (niveau 1)

1. Ouvre l'onglet **Issues** et trouve l'issue à ton nom, ou une issue « Fiche libre ». Écris « Je prends » en commentaire.
2. Clique **Fork** en haut à droite, puis **Create fork**.
3. Dans ton fork, ouvre le dossier `_membres`, puis **Add file › Create new file**.
4. Nomme le fichier `prenom-nom.md` : en minuscules, sans accents ni espaces (exemple : `awa-diallo.md`).
5. Colle le modèle ci-dessous et remplace par tes informations.
6. **Commit changes**, puis **Contribute › Open pull request**.
7. Dans la description, écris `Closes #12` avec le numéro de ton issue, puis **Create pull request**.

```yaml
---
nom: Awa Diallo
pseudo: awadiallo
filiere: 1re année, Génie informatique
aime: [Python, football, manga]
devise: "J'apprends en cassant des choses"
---
```

- `pseudo` : ton pseudo GitHub. Le site affiche ta photo de profil tout seul.
- `aime` : entre 1 et 5 choses, entre crochets, séparées par des virgules.
- Garde les deux lignes `---`.

## En ligne de commande (niveau 2)

```bash
git clone https://github.com/TON-PSEUDO/atelier-github.git
cd atelier-github
git switch -c fiche-awa
# crée _membres/awa-diallo.md avec ton éditeur
git add _membres/awa-diallo.md
git commit -m "Ajoute la fiche d'Awa"
git push -u origin fiche-awa
```

Puis, sur GitHub, clique **Compare & pull request**.

## Pour aller plus loin (niveau 3)

- **Review** : ouvre la PR d'un voisin, onglet **Files changed**, commente une ligne, puis **Review changes › Approve**.
- **Le robot** : à chaque PR, [`.github/workflows/verifier.yml`](.github/workflows/verifier.yml) lance [`verifier_fiches.py`](verifier_fiches.py). Une coche verte veut dire que la fiche est prête ; une croix rouge, clique **Details** pour lire ce qu'il faut corriger.
- **La publication** : après chaque merge, [`.github/workflows/publier.yml`](.github/workflows/publier.yml) construit la page avec [`construire_site.py`](construire_site.py) et la publie sur GitHub Pages.

## Pour l'animateur

- Tester une fiche en local : `python verifier_fiches.py`
- Construire la page en local : `python construire_site.py`, puis ouvrir `_site/index.html`
- Projeter le site en direct : ajouter `?live` à l'adresse du site ; la grille se met à jour toute seule.
- Étoile bonus : ajouter `etoile: oui` dans une fiche.
