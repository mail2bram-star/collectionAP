# Collection AP — Guide de prise en main

Un catalogue personnel de bandes dessinées, prérempli à partir des 15 documents transmis. Il contient **1 303 fiches**, et non un décompte de 1 303 volumes physiques.

## 1. L’utiliser tout de suite, sans installation

Ouvrir **index.html** dans un navigateur. Le fichier autonome fourni séparément, **Collection_AP.html**, est identique. Il contient le catalogue et les textes sources : aucun autre fichier n’est nécessaire pour rechercher, ajouter ou modifier une fiche.

Les modifications sont conservées dans le stockage IndexedDB du navigateur, lorsque celui-ci l’autorise. Garder le même navigateur, le même profil et le même emplacement de fichier. Éviter la navigation privée et ne pas effacer les données du navigateur sans sauvegarde. Certains navigateurs ou aperçus de pièces jointes restreignent ce stockage.

**Vérifier l’indication en bas du menu :**
- « Conservé sur cet appareil » : le navigateur a accepté le stockage.
- « Stockage temporaire » : les changements disparaîtront à la fermeture. Exporter le JSON, puis utiliser le mode serveur ci-dessous.

**Premier essai recommandé :** modifier une note, fermer puis rouvrir le fichier et vérifier sa présence. Faire ensuite une sauvegarde JSON.

Le site n’est pas publié sur Internet. La version autonome ne synchronise pas les appareils. Le fichier HTML contient toute la collection : ne pas le placer sur un hébergement public en pensant que l’interface fournit une protection par mot de passe.

## 2. Les actions du quotidien

**Rechercher.** La barre principale explore titre, série, auteurs, notes et identifiants. Les filtres Auteur, Série, Année, Format et Statut se combinent. Les accents et les majuscules ne bloquent pas la recherche. Le filtre Année porte sur la publication de l’exemplaire, et non le repère de création de sa série. Le raccourci clavier `/` active la recherche.

**Ajouter.** Cliquer sur « Ajouter un album ». Seul le titre est obligatoire ; les champs inconnus peuvent rester vides.

**Modifier.** Ouvrir une fiche, puis « Modifier ». Il est possible de renseigner l’édition, l’éditeur, l’état, l’emplacement, les dates, les prix et les notes. Le texte d’origine n’est jamais remplacé par ces modifications.

**Enregistrer une vente.** Ouvrir la fiche et cliquer sur « Marquer vendu ». Renseigner la date et, facultativement, le prix. La fiche reste accessible dans « Ventes & mouvements ». « Remettre en collection » annule le statut vendu ; l’ancienne vente reste documentée.

**Attention aux lots.** Une fiche « Série complète » ou « Lot » n’est pas un album individuel. Marquer le lot vendu signifie que tout le lot est vendu. Pour une vente partielle, créer une fiche pour l’album vendu et modifier la description du lot restant. Il n’y a pas de décomposition automatique des lots.

**Archiver.** Dans Modifier, « Archiver » retire la fiche de la consultation courante sans la supprimer définitivement. Les archives sont accessibles depuis le journal et restent restaurables.

**Vérifier.** La rubrique « À vérifier » rassemble 379 notices signalées lors de l’import. Les autres notices importées ne constituent pas pour autant des identifications certifiées. Cocher « Fiche vérifiée sur l’exemplaire » seulement après contrôle.

## 3. Sauvegarder et changer d’ordinateur

Le bouton **Sauvegarder / restaurer** permet d’exporter un fichier JSON contenant toutes les fiches, les photos importées, les textes sources et le journal. Ce fichier est la sauvegarde complète ; l’export CSV de la vue n’est pas une sauvegarde restaurable.

Sur un autre appareil, ouvrir le site, choisir une sauvegarde JSON et utiliser :
- **Fusionner** pour ajouter uniquement les nouveaux identifiants, sans écraser les fiches existantes ;
- **Remplacer** pour retrouver exactement le contenu du fichier de sauvegarde.

Le programme demande confirmation et déclenche le téléchargement d’une copie de l’état précédent avant restauration. Vérifier que le navigateur a bien enregistré ce téléchargement. Conserver régulièrement des copies sur un autre support. Une modification faite sur un appareil ne rejoint pas automatiquement une copie locale d’un autre appareil.

## 4. Couvertures et cotes : ce qui est inclus

**Couvertures.** Huit fiches comportent un lien vers un visuel de référence : quatre Tintin, La ballade de la mer salée, Blacksad, Philémon et Chaminou. Leur affichage nécessite Internet et dépend du site source. Les visuels de Blacksad et Philémon illustrent une notice de série, et non tous ses volumes. Aucun des huit visuels n’est présenté comme une identification certaine de l’édition possédée.

Chaque fiche permet de :
- ajouter une photo JPEG, PNG ou WebP de son propre album (réduite à 1 100 pixels au plus grand côté et intégrée à la sauvegarde) ;
- saisir une URL d’image et sa provenance ;
- lancer une recherche Open Library et choisir explicitement un visuel. Cette recherche peut trouver une autre langue, un autre tome ou une réédition. Elle n’écrase pas les métadonnées de la fiche.

Le service Open Library dépend de sa disponibilité et de ses quotas. Son chemin d’erreur a été testé ; l’accès en direct depuis le navigateur n’a pas pu être validé dans l’environnement de construction. Aucun téléchargement massif de couvertures n’a été effectué.

**Cotes.** Aucune cote financière n’a été inventée ni attribuée automatiquement. Les champs permettent d’enregistrer une valeur basse et haute, la source (BDM, Bédéthèque, expertise...), une référence et une date. Pour une cote unique, renseigner la même valeur dans les deux champs.

Le total affiché comprend uniquement les valeurs explicitement confirmées des fiches individuelles en collection ou à vendre, jamais les lots ou fiches vendues. Ce total est **partiel**, pas une valorisation de toute la collection. Les doublons non résolus peuvent encore produire un double compte si plusieurs fiches correspondantes sont cotées : les traiter avant de valider les valeurs.

Le bouton Bédéthèque ouvre la fiche exacte lorsqu’un lien est renseigné ; sinon il ouvre une recherche Google limitée à bedetheque.com. Il ne prétend pas disposer d’une API BDM ou Bédéthèque.

## 5. Mode serveur : une vraie base partagée

Le serveur fourni utilise Python et SQLite, sans bibliothèque Python externe. Utiliser Python 3.10 ou plus récent.

Depuis le dossier décompressé :

```sh
python3 server.py
```

Sur Windows :

```powershell
py -3 server.py
```

Ouvrir `http://127.0.0.1:8765` dans un navigateur. Les lanceurs `demarrer.command` (macOS) et `demarrer.bat` (Windows) exécutent cette commande. La fenêtre du serveur doit rester ouverte pendant l’utilisation. Arrêter avec Ctrl+C.

Au premier lancement, le serveur crée `storage/collection.sqlite3` depuis l’inventaire initial. Les modifications déjà faites dans le HTML autonome doivent être transférées via Exporter puis Restaurer. Les 20 versions précédentes sont conservées dans `storage/backups/`. Elles ne remplacent pas une sauvegarde sur un autre appareil.

### Accès distant / hébergement

Aucun domaine ni hébergement n’a été déployé. Le serveur fourni est une base de déploiement pour un petit usage privé, pas une plateforme publique auditée. Le fichier Dockerfile est fourni mais le déploiement Docker n’a pas été testé ici.

Pour le partager, configurer un hébergement avec HTTPS, un disque persistant et sauvegardé, et un accès authentifié. Ne pas exposer directement le serveur HTTP Python sur Internet. L’authentification fournie est commune à la collection (pas de comptes individuels ni de rôles lecture seule).

Variables de configuration :

| Variable | Rôle |
|---|---|
| `BD_PASSWORD` | Mot de passe choisi par l’administrateur ; 16 caractères minimum pour une écoute réseau. |
| `BD_USERNAME` | Identifiant HTTP Basic, `collection` par défaut. |
| `BD_ALLOWED_HOSTS` | Hôtes autorisés, séparés par des virgules : domaine ou IP du serveur, sans protocole ni port. |
| `BD_DATA_DIR` | Dossier persistant pour SQLite et les sauvegardes. |
| `PORT` | Port du serveur, 8765 par défaut. |

Le serveur refuse une écriture faite depuis une ancienne révision : en cas de modification simultanée, il demande de recharger plutôt que d’écraser silencieusement le travail de l’autre appareil. Il n’y a pas de fusion en temps réel. Il ne sert jamais les fichiers de base de données, les sauvegardes ou les documents originaux comme fichiers publics.

## 6. Le contenu de l’import

| Type | Fiches |
|---|---:|
| Albums | 894 |
| Intégrales | 95 |
| Lots / séries complètes | 107 |
| Essais / bibliographie / autres documents | 164 |
| Revues | 31 |
| Repères documentaires hors inventaire possédé | 12 |
| **Total** | **1 303** |

Les dates de chapitre ont été conservées dans un champ distinct des années d’exemplaire. Les titres abrégés, fautes d’orthographe, années incomplètes et ambiguïtés restent visibles dans les sources. Les attributions d’auteurs de certaines fiches sont héritées de la série ; elles doivent être vérifiées pour le volume concerné. Les rubriques « Documents d’origine » et « Quelques dates » gardent les informations non assimilables à des exemplaires physiques.

Les 15 ODT originaux sont inclus dans `sources-originales/`. Leur texte intégral extrait est inclus dans le site. Les lignes mentionnées sur les fiches sont les lignes non vides extraites, pas les numéros de pages des ODT.

## 7. Fichiers et maintenance

- `index.html` : application autonome, données initiales incluses.
- `app.js`, `app.css` : code source de l’interface.
- `server.py` : API et persistance SQLite.
- `data/catalogue.json` : import initial, jamais remplacé par les sauvegardes d’utilisation.
- `data/cover-sources.json` : provenance des huit illustrations.
- `sources-originales/` : les ODT fournis.
- `tools/` : scripts d’extraction et de construction.
- `RAPPORT_TESTS.md` : contrôles effectués et limites.

Après modification de `app.js`, `app.css` ou du catalogue initial, reconstruire le HTML :

```sh
python3 tools/package_html.py
```

Réimporter les ODT n’est normalement pas nécessaire. Cette opération reconstruit uniquement l’import initial, pas la base de travail ni les corrections manuelles. Pour la reproduire volontairement :

```sh
python3 -m pip install -r requirements-import.txt
python3 tools/extract.py
python3 tools/build_catalogue.py
python3 tools/enrich.py
python3 tools/package_html.py
```

Toujours exporter la base de travail avant une mise à jour. **Aucune synchronisation avec les fichiers ODT n’est automatique.**
