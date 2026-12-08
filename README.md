# Mon Patrimoine

Appli web personnelle de suivi de patrimoine (PEA, crypto, livrets, immobilier, objectifs, projections).
Un seul fichier `index.html`, installable sur téléphone et PC, utilisable hors connexion.

- **Tes données restent dans ton navigateur** (jamais envoyées nulle part, jamais dans ce dépôt).
- **Cours des ETF automatiques** : un workflow GitHub Actions récupère les cours toutes les heures en semaine
  et les publie dans `prices.json`. L'appli les lit au lancement et via le bouton ↻.
- **Cours du BTC** : lu directement chez CoinGecko (secours : `prices.json`).
- **Règle des prix** : le plus récent gagne. Une saisie manuelle reste en place jusqu'à l'arrivée d'un cours plus récent.

## Mise en ligne (une seule fois)

1. Crée un dépôt GitHub (par ex. `patrimoine`) et envoie-y **tout le contenu de ce dossier** (y compris `.github/`).
   Sur Mac, le dossier `.github` est invisible dans le Finder : affiche-le avec ⌘ + ⇧ + `.` avant de glisser-déposer,
   ou utilise GitHub Desktop / `git`.
2. Dépôt → **Settings → Pages → Build and deployment → Source : GitHub Actions**.
3. Onglet **Actions → « Cours + déploiement » → Run workflow**. Au bout d'une minute, l'adresse du site apparaît
   dans le job (`https://<ton-pseudo>.github.io/<dépôt>/`).
4. Ouvre cette adresse sur ton téléphone puis :
   - **iPhone (Safari)** : Partager → *Sur l'écran d'accueil*.
   - **Android (Chrome)** : menu ⋮ → *Installer l'application*.
   - **PC (Chrome/Edge)** : icône d'installation dans la barre d'adresse.

> ⚠️ Un dépôt **public** rend le site public : c'est pour ça que le code ne contient **aucune donnée perso**.
> N'ajoute jamais un fichier d'export (`patrimoine-donnees-*.json`) au dépôt (le `.gitignore` t'en protège).

## Passer tes données d'un appareil à l'autre

Chaque appareil a ses propres données. Pour les copier :

1. Sur l'appareil source : bouton **⬇ Exporter** en haut de l'accueil → un fichier `patrimoine-donnees-AAAA-MM-JJ.json`
   (sur téléphone : menu Partager → *Enregistrer dans Fichiers*, AirDrop, mail à toi-même…).
2. Sur l'autre appareil : bouton **⬆ Importer** → choisis le fichier. Ça **remplace** les données de cet appareil.

L'import accepte aussi les anciennes sauvegardes `patrimoine-sauvegarde-*.html`.
Un rappel mensuel t'invite à exporter à partir du 15 de chaque mois.

## Changer d'ETF

- `scripts/fetch_prices.py` : modifie `TICKERS` (symbole Yahoo Finance, suffixe `.PA` pour Euronext Paris).
- `index.html` : modifie `PRICE_KEYS` (même clé que dans `TICKERS`).

## Limites à connaître

- Les cours viennent de l'API non officielle de Yahoo Finance : décalage possible de quelques minutes, et elle
  peut changer. Si elle ne répond pas, les derniers cours publiés sont conservés et un avertissement apparaît
  dans le job Actions ; la saisie manuelle reste toujours possible.
- GitHub désactive les workflows planifiés d'un dépôt sans aucune activité pendant 60 jours : si les cours
  s'arrêtent, réactive le workflow dans l'onglet Actions (ou pousse un petit changement).
- Les cours sont ceux de la dernière cotation connue (pas du temps réel).

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `index.html` | L'application complète |
| `manifest.json`, `icons/` | Installation sur l'écran d'accueil |
| `sw.js` | Mode hors connexion |
| `scripts/fetch_prices.py` | Récupération des cours |
| `.github/workflows/deploy.yml` | Mise à jour des cours + publication sur GitHub Pages |
