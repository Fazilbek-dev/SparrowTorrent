[English](README.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Português](README.pt.md) · **Français** · [Deutsch](README.de.md) · [Türkçe](README.tr.md) · [Українська](README.uk.md) · [O‘zbekcha](README.uz.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

# Sparrow Torrent

Un client BitTorrent simple pour Windows 10/11 (x64), écrit en Python avec libtorrent et PySide6. L’application parle 11 langues. Elle n’a pas besoin des droits d’administrateur et n’écrit que dans `%APPDATA%\SparrowTorrent\` et dans `HKCU`.

Auteur : Fazilbek (Fazilbek-dev).

**À propos du nom.** Avant la version 0.4.0, l’application s’appelait « Vorobey » (« moineau » en russe), et avant la 0.4.1 son fichier s’appelait `TorrentClient.exe` et ses dossiers `TorrentClient`. À la mise à jour, l’application passe d’elle-même dans le nouveau dossier, et vos téléchargements et paramètres sont conservés. Seul le programme d’installation s’appelle toujours `TorrentClient-Setup-<version>.exe` : les versions précédentes trouvent la mise à jour grâce à ce nom.

Ce qui a changé dans chaque version : [journal des modifications](docs/changelog/CHANGELOG.fr.md).

## Installation

1. Téléchargez `TorrentClient-Setup-<version>.exe` sur la page des [versions](https://github.com/Fazilbek-dev/SparrowTorrent/releases/latest) et lancez-le.
2. Si Windows affiche « Windows a protégé votre ordinateur », cliquez sur « Informations complémentaires », puis sur « Exécuter quand même ». Cela arrive parce que le programme d’installation n’a pas de signature numérique.
3. L’application s’installe dans `%LOCALAPPDATA%\Programs\Sparrow Torrent`. Dans l’assistant, vous pouvez laisser cochée la case « Ouvrir les fichiers .torrent et les liens magnet avec cette application » et ajouter un raccourci sur le bureau.

Le programme d’installation parle la langue de Windows : anglais, russe, espagnol, portugais du Brésil, français, allemand, turc, ukrainien ou japonais. Avec une autre langue de Windows, il est en anglais.

**Désinstallation.** « Paramètres » de Windows → « Applications » → « Sparrow Torrent » → « Désinstaller ». Si l’application est ouverte, on vous proposera de la fermer. Le programme de désinstallation demande s’il faut supprimer les paramètres et la liste des téléchargements. Les fichiers téléchargés ne sont jamais supprimés, quelle que soit la réponse.

## Mise à jour

- Dans l’application : bouton en forme d’engrenage → « Rechercher des mises à jour… ». S’il y a une nouvelle version, l’application affiche une fenêtre avec les nouveautés. « Mettre à jour » télécharge le programme d’installation, vérifie la signature de la version et la somme de contrôle du programme d’installation, installe la nouvelle version sans rien demander et relance l’application. Les téléchargements et les paramètres sont conservés.
- Pour une recherche automatique, cochez « Rechercher les mises à jour automatiquement » dans « Paramètres → Général ». C’est désactivé par défaut. Une fois activée, la première recherche a lieu une minute après le lancement, puis une fois par jour.
- L’application ne contacte GitHub (`github.com` et `*.githubusercontent.com`, vers lequel les téléchargements sont redirigés ; l’API GitHub n’est pas utilisée) que lorsque vous cliquez sur ce bouton ou si la case est cochée. Avant de vous demander quoi que ce soit, elle ne télécharge que le manifeste, la signature et la liste des modifications parmi les fichiers de la version (quelques Ko). Le programme d’installation n’est ni téléchargé ni installé sans votre accord.
- Les nouveautés s’affichent dans la langue de l’application (à partir de la 0.4.0 ; la version 0.3.x les affiche en russe).
- La version 0.1.0 ne sait pas se mettre à jour toute seule : une fois, lancez vous-même le nouveau programme d’installation par-dessus l’ancienne version (si l’application est ouverte, il proposera de la fermer). Ensuite, les mises à jour arrivent depuis l’application.
- Lors de la première installation, Windows peut afficher « Windows a protégé votre ordinateur » (SmartScreen), car le programme d’installation n’est pas signé par un certificat d’éditeur. Cliquez sur « Informations complémentaires », puis sur « Exécuter quand même ». Les mises à jour depuis l’application sont vérifiées par une signature de version distincte ; un fichier que l’application a téléchargé elle-même n’est pas marqué par Windows comme « provenant d’Internet », donc cette fenêtre n’apparaît en général pas lors d’une mise à jour.

## Langue

Bouton en forme d’engrenage → « Paramètres… » → « Apparence » → « Langue ». Il y a 11 langues, chacune écrite dans sa propre langue, et « Comme Windows » : l’application prend la langue de Windows, ou l’anglais si elle ne l’a pas. La nouvelle langue s’applique dès que vous cliquez sur « Enregistrer », sans redémarrage.

Une nouvelle installation commence avec « Comme Windows ». Si vous avez fait la mise à jour depuis la 0.3.x, l’application reste en russe jusqu’à ce que vous choisissiez une autre langue.

Les nombres, les tailles et la durée suivent les règles de la langue : « 0,12× » et « Mo/s » en français, « 0.12× » et « MB/s » en anglais, « 10分23秒 » en chinois et en japonais.

## Utilisation

**États.** Chaque carte de torrent dit en mots simples ce qui se passe : téléchargement, en partage avec d’autres, en attente, en pause, vérification, erreur. Si un torrent s’est arrêté, la carte explique pourquoi et quoi faire.

**Vitesse et durée.** La vitesse est affichée en Mo/s (octets) et, à côté, environ en Mbit/s (bits) : les fournisseurs d’accès comptent en général en bits. Le temps restant inclut les secondes.

**Priorité du torrent.** La priorité n’accélère rien : elle décide quels torrents se téléchargent maintenant. Un torrent en priorité « Haute » prend tout de suite une place de téléchargement. Le plus bas des torrents en cours passe « En attente » et affiche « Reprendra après … ». Les torrents en pause ne sont pas concernés.

**Priorité des fichiers.** Dans l’onglet « Fichiers », chaque fichier a « Haute », « Normale », « Basse » ou « Ne pas télécharger ». Une case décochée signifie « Ne pas télécharger ».

**Partager avec des amis.** « Partager… » dans la barre d’outils : choisissez un fichier ou un dossier et copiez le lien pour un ami. Le torrent n’est annoncé nulle part, donc seule la personne qui a le lien obtiendra les fichiers (à ouvrir dans Sparrow Torrent). Votre ordinateur doit être joignable : le port du routeur est ouvert par UPnP. Si votre adresse change, copiez de nouveau le lien depuis le menu du torrent. Supprimer votre propre partage ne supprime pas les fichiers.

**Veille et extinction.** Pendant un téléchargement, l’ordinateur ne se met pas en veille (on peut le désactiver dans « Général »). « Éteindre l’ordinateur quand tout est téléchargé » se trouve dans le menu de l’engrenage et dans la zone de notification, avec un compte à rebours de 60 secondes et « Annuler ».

**Catégories.** Les films, la musique, les programmes et les livres sont téléchargés chacun dans leur dossier. L’application suggère la catégorie dans la fenêtre d’ajout d’après le contenu du torrent ; vous pouvez la changer là ou dans le menu du torrent (ce qui est déjà téléchargé est déplacé). La liste des catégories est à gauche ; vos propres catégories et dossiers sont dans « Paramètres → Catégories ».

**Dossier pour les téléchargements en cours.** « Paramètres → Catégories → Pendant le téléchargement, garder les fichiers dans un dossier » : ce qui n’est pas terminé reste à part, ce qui est terminé passe dans le dossier de la catégorie.

**Dossier surveillé.** « Ajouter les fichiers .torrent d’un dossier » : déposez un .torrent dans le dossier choisi et il est ajouté tout seul ; le fichier est renommé en « .torrent.added ».

**Ajouter par lien.** Le bouton « Par lien » accepte un lien magnet ou l’adresse d’un fichier .torrent (http:// ou https://) ; vous pouvez aussi faire glisser un lien depuis le navigateur. Le fichier est téléchargé par le même chemin que les torrents (avec « Masquer mon adresse » : via le proxy ou uniquement via le VPN). Pour les sites qui demandent une connexion, téléchargez le .torrent dans le navigateur.

**Importer des torrents de qBittorrent et d’uTorrent.** Menu de l’engrenage → « Importer depuis un autre programme… » (au premier lancement, l’application le propose d’elle-même, une seule fois). Fermez l’ancien programme et cochez les torrents : ils arrivent avec leurs dossiers, la pause, le choix des fichiers et les catégories ; les fichiers restent où ils sont. Depuis qBittorrent sans revérification, depuis uTorrent après la vérification des fichiers. Rien ne change dans l’ancien programme.

**Mode discret.** La tortue en bas de la fenêtre active des limites de vitesse discrètes (par défaut 1 Mo/s en téléchargement, 205 Ko/s en envoi) pour que les torrents ne gênent pas quand vous avez besoin d’internet. Dans « Paramètres → Vitesse », vous pouvez définir vos propres limites et un horaire par heure et jours de la semaine.

**Partager jusqu’à.** « Paramètres → Général » : sans limite, jusqu’à avoir partagé autant, 24 heures ou 7 jours, puis mettre en pause (« Partage terminé ») ou retirer de la liste (les fichiers restent). Un torrent peut avoir sa propre valeur dans son menu.

**Regarder pendant le téléchargement.** Dans le menu du torrent ou par clic droit sur un fichier vidéo dans l’onglet « Fichiers ». Le fichier se télécharge dans l’ordre ; quand son début est prêt, le bouton « Regarder » l’ouvre dans votre lecteur. Si le téléchargement est plus lent que la lecture, le lecteur attendra.

**Masquer mon adresse.** « Paramètres → Avancé » : « Ne pas masquer » (par défaut), « Via le VPN » (les torrents ne fonctionnent que par la connexion choisie ; si elle disparaît, ils se mettent en pause, et si elle revient, ils reprennent) ou « Via un proxy SOCKS5 » (le mot de passe est stocké chiffré par Windows, il y a un bouton « Vérifier »). Si le proxy ne laisse pas passer l’UDP, les torrents sans trackers ne trouveront pas de pairs : pour la pleine vitesse, prenez un VPN ou « Ne pas masquer ».

**Programmes dans les torrents.** Les programmes (`.exe`, `.msi`, `.bat`, raccourcis `.lnk`, etc.) présents dans un torrent ne sont pas téléchargés par défaut : une barre avec le bouton « Les télécharger aussi » apparaît au-dessus de la liste des fichiers. Les fichiers qui se font passer pour autre chose (par exemple `film.mp4.exe`) sont affichés en rouge et ne peuvent être cochés qu’à la main. Chaque fichier téléchargé reçoit la marque « provenant d’Internet », comme depuis un navigateur, donc Windows demande confirmation avant de lancer un programme.

**Envoyé : 0,12× du volume téléchargé.** C’est ce que vous avez donné aux autres par rapport à ce que vous avez téléchargé : 0,12× veut dire que vous avez envoyé 12 % du volume téléchargé. Cela ne compte que sur les trackers privés, qui exigent de garder ce nombre assez haut. Sur les torrents publics, cela n’a aucun effet.

**Dossier à part.** Par défaut, chaque torrent va dans son propre dossier à l’intérieur du dossier choisi, même s’il ne contient qu’un fichier. Pour désactiver cela, décochez « Mettre dans un dossier à part » dans la fenêtre d’ajout (le choix est mémorisé) ou « Mettre chaque torrent dans son propre dossier » dans « Paramètres → Général ».

**L’espace libre** est affiché dans la fenêtre d’ajout et dans la barre d’état.

**Erreur de dossier.** Sur une carte d’erreur, le bouton « Choisir un autre dossier » ne déplace rien : le torrent se met à chercher dans le nouveau dossier et vérifie à nouveau les fichiers.

**Apparence.** Bouton en forme d’engrenage → « Paramètres… » → « Apparence » : thème « Sombre », « Clair » ou « Comme Windows », cinq couleurs d’accentuation, texte « Normale » ou « Grande », et la langue. La fenêtre se souvient de sa taille, de sa position et de l’écran. L’engrenage propose aussi « Rechercher des mises à jour… », « À propos » et « Quitter ».

**Supprimer les fichiers.** En retirant un torrent de la liste, vous pouvez aussi supprimer ses fichiers téléchargés : ils vont dans la Corbeille. Si le lecteur n’a pas de Corbeille, l’application redemande, et le bouton indique « Supprimer définitivement ».

## Reprendre des téléchargements d’un autre client

Depuis qBittorrent, uTorrent et BitTorrent, le plus simple est de tout importer d’un coup : menu de l’engrenage → « Importer depuis un autre programme… ». Depuis d’autres programmes, à la main :

1. Ajoutez le même fichier `.torrent` ou lien magnet dans Sparrow Torrent.
2. Dans la fenêtre d’ajout, choisissez le dossier où se trouvent déjà les fichiers téléchargés.
3. L’application vérifie ces fichiers d’elle-même (état « Vérification ») et ne télécharge que ce qui manque. Pour un lien magnet, la vérification commence dès que les informations du torrent sont arrivées.

« Vérifier les fichiers » dans le menu du torrent ne sert que si vous avez mis les fichiers dans le dossier après avoir ajouté le torrent.

## Comment s’assurer que l’application n’utilise pas le réseau plus que nécessaire

- Le test `tests/test_no_network.py` vérifie que le code ne contient pas d’imports réseau interdits (`socket`, `urllib`, `http`, `ssl`, `requests`, `QtNetwork` et d’autres). Les exceptions sont `torrentclient/updater.py` : il a le droit d’utiliser `urllib`, `ssl` et `http`, et le test vérifie que toutes ses adresses mènent uniquement à `https://github.com/Fazilbek-dev/SparrowTorrent/` ; et `torrentclient/link_fetch.py` : il ne télécharge un .torrent qu’à partir d’un lien que vous avez vous-même collé ou glissé (« Par lien »), par le même chemin que les torrents.
- Le module `libtorrent` n’est importé que dans `torrentclient/engine.py`.
- Dans le mode « Via un proxy SOCKS5 », l’application se connecte au proxy que vous avez indiqué pour le vérifier (`torrentclient/proxy_check.py` et `torrentclient/link_fetch.py` sont les seuls modules auxquels le test autorise `socket`).
- Dans le « Moniteur de ressources » de Windows, onglet « Réseau », on ne doit voir que des connexions avec des pairs, des trackers, le DHT et votre routeur. La recherche de mises à jour n’y apparaît qu’après un clic sur « Rechercher des mises à jour… » ou si la recherche automatique est activée, et uniquement vers GitHub. Il n’y a pas de statistiques.

## Corriger une traduction

Tous les textes d’une langue sont dans un seul fichier, `torrentclient/i18n/<code>.py`. Les textes français sont dans [torrentclient/i18n/fr.py](torrentclient/i18n/fr.py).

1. Trouvez le texte dans `TEXTS` (les formes qui dépendent d’un nombre sont dans `PLURALS`) et modifiez-le. Laissez tels quels les champs comme `{name}` et les accolades `{{ }}`.
2. Lancez les tests : `.venv\Scripts\python -m pytest tests/test_i18n_catalogs.py -q`. Ils repèrent une clé manquante, un champ cassé ou du jargon technique sur l’écran principal.

Si vous ne voulez pas toucher au code, ouvrez une issue sur [GitHub](https://github.com/Fazilbek-dev/SparrowTorrent/issues) avec le texte actuel, l’endroit où vous l’avez vu et votre correction.

## Pour les développeurs

Il faut Python 3.13 : libtorrent n’a pas de builds pour 3.14.

```powershell
py install 3.13
py -V:3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

Lancer depuis les sources :

```powershell
.venv\Scripts\python -m torrentclient
```

Tests :

```powershell
.venv\Scripts\python -m pytest -q
```

Les tests tournent sans fenêtres : `tests/conftest.py` règle `QT_QPA_PLATFORM=offscreen` par défaut. Pour que les captures d’écran dans ce mode affichent le texte, définissez `QT_QPA_FONTDIR=C:/Windows/Fonts`. `tools/demo.py` fait des captures des fenêtres.

### Organisation du code

- `torrentclient/i18n/` : les traductions. `__init__.py` garde la langue actuelle et les fonctions `t()` (texte par clé) et `tp()` (forme selon le nombre) ; si une clé manque dans une langue, on prend l’anglais, puis le russe. Chaque `<code>.py` est une langue : `NAME`, `TEXTS`, `PLURALS`, `plural_index`, `NUMBERS` (séparateur décimal, unités, durée) et `FORBIDDEN` (jargon interdit sur l’écran principal). `plurals.py` contient les règles de pluriel communes. L’ordre de `LANGUAGES` est l’ordre de la liste dans les paramètres.
- `torrentclient/ui/` : l’interface. `theme.py` (thèmes, couleurs d’accentuation, taille du texte), `icons.py` et `icons/` (icônes au trait recolorées selon le thème), `wording.py` (textes des états et des indications en mots simples), `formatting.py` (tailles, vitesse et durée dans la langue actuelle), `qt_translations.py` (boutons standard de Qt dans la langue actuelle), `torrent_list.py` (modèle, filtre et dessin des cartes), `sidebar.py` (filtres à gauche), `status_bar.py` (barre d’état), `window_geometry.py` (taille, position et écran), `torrent_actions.py` (actions du menu du torrent), `widgets.py` (widgets communs).
- Hors interface : `torrentclient/engine.py` (libtorrent), `torrentclient/disk.py` (espace libre), `torrentclient/updater.py` (mises à jour). Outils : `tools/make_icon.py` (icône), `tools/version_info.py` (propriétés de l’exe), `tools/release.py` (signature de la version et notes de modifications).

### Ajouter une langue

1. Copiez `torrentclient/i18n/en.py` en `torrentclient/i18n/<code>.py` et traduisez : `NAME` (le nom de la langue dans cette langue), `TEXTS`, `PLURALS` avec autant de formes qu’il en faut, `plural_index`, `NUMBERS` et `FORBIDDEN`.
2. Ajoutez le code dans `LANGUAGES` de `torrentclient/i18n/__init__.py`. Si Windows désigne la langue par un code inhabituel, vérifiez `resolve_system()` dans le même fichier.
3. Tests : ajoutez la langue dans `tests/numbers_table.py` (`SPEC`, `PERCENT`, `ETA`) et dans `NAMES`, `PLURAL_RULES` et, pour une langue en alphabet latin, `LATIN_SCRIPT` de `tests/test_i18n_catalogs.py`. Pour une écriture sans espaces entre les mots, ajoutez-la à `SUBSTRING_LANGUAGES` dans `torrentclient/ui/wording.py`.
4. Si Inno Setup fournit un fichier de messages pour cette langue (`compiler:Languages\<Name>.isl`), ajoutez-le dans `[Languages]` et `[CustomMessages]` de `installer/TorrentClient.iss` et dans `INSTALLER_LANGUAGES` de `tests/test_build_files.py`. Sinon, le programme d’installation sera en anglais pour cette langue.
5. Écrivez `docs/changelog/CHANGELOG.<code>.md` avec une section pour la version actuelle et `README.<code>.md`, et ajoutez la langue dans la barre des langues de chaque README (et dans `README_BAR` de `tests/test_build_files.py`).
6. Lancez tous les tests. `build.ps1` embarque tous les dictionnaires de lui-même. Les boutons standard de Qt sont traduits si PySide6 contient `qtbase_<code>.qm` ; sinon, ils restent en anglais.

### Compilation

```powershell
powershell -File build.ps1
```

Le script construit le dossier de l’application `dist\SparrowTorrent` avec PyInstaller (mode `--onedir`), puis le programme d’installation `dist\TorrentClient-Setup-<version>.exe` avec Inno Setup. La version est lue dans `torrentclient/__init__.py`.

Seulement le dossier de l’application, sans programme d’installation :

```powershell
powershell -File build.ps1 -NoInstaller
```

Le programme d’installation demande Inno Setup 6 (seulement pour la compilation ; les utilisateurs n’en ont pas besoin). Installez-le d’une de ces façons :

- `choco install innosetup` depuis un PowerShell lancé en administrateur ;
- le programme d’installation officiel de jrsoftware.org, option « Install for me only ».

`build.ps1` cherche `ISCC.exe` dans `PATH`, dans `%LOCALAPPDATA%\Programs\Inno Setup 6`, dans `C:\Program Files (x86)\Inno Setup 6` et dans `C:\Program Files\Inno Setup 6`.

L’icône `torrentclient/ui/icon.ico` est construite à partir de `docs/superpowers/specs/assets/vorobey/icon-source.png` avec `.venv\Scripts\python.exe -m tools.make_icon` (tailles 16, 20, 24, 32, 40, 48, 64, 256). `build.ps1` prend les propriétés de `SparrowTorrent.exe` (description et produit « Sparrow Torrent ») dans `tools/version_info.py`.

### Publier une nouvelle version

1. Augmentez `__version__` dans `torrentclient/__init__.py`.
2. Ajoutez une section `## <version>` avec les modifications dans `CHANGELOG.md` (en russe) et la même section dans chaque traduction `docs/changelog/CHANGELOG.<code>.md` (toutes les langues de l’application).
3. Faites un commit de tout : le dossier de travail doit être propre.
4. Envoyez le commit sur GitHub : `git push`.
5. Lancez :

```powershell
powershell -File build.ps1 -Release
```

Le dépôt GitHub doit être public : avec un dépôt privé, l’application reçoit une erreur 404 et dit à tout le monde « Vous avez la dernière version ». Le script refuse de continuer si le dépôt n’est pas public, si git a des modifications non validées, si le commit actuel n’est pas envoyé sur GitHub, si `gh` n’est pas connecté, si la version `v<version>` existe déjà sur GitHub ou s’il manque la section de la version dans `CHANGELOG.md` ou dans une traduction `docs/changelog/CHANGELOG.<code>.md`. Ensuite, il construit le programme d’installation, signe le manifeste `dist\update.json` (et `dist\update.json.sig`), écrit les notes de modifications `dist\release-notes.md` (en russe, pour la 0.3.x) et `dist\release-notes.<code>.md` dans toutes les langues (l’application affiche le fichier de sa langue), le texte de la page de version `dist\release-body.md` (anglais et russe en entier, les autres langues dans des blocs repliés) et demande s’il faut publier la version (y/n). Ce n’est qu’après `y` qu’il appelle `gh release create`. Il faut GitHub CLI installé et connecté (`gh auth login`) et la clé de publication.

La première fois, créez la clé avec `.venv\Scripts\python -m tools.release keygen` ; sa partie publique va dans `torrentclient/update_key.py`.

**Faites une sauvegarde de `%USERPROFILE%\.torrentclient-release\release.key`.** Sans ce fichier, impossible de publier une mise à jour : les applications installées n’acceptent que les mises à jour signées avec cette clé. Ne faites jamais de commit de ce fichier et ne le donnez à personne.
