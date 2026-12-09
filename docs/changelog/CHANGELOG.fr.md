# Journal des modifications

## 0.6.4

Les dernières petites choses après 0.6.1–0.6.3.

- Le dossier surveillé ne prend un .torrent qu’une fois celui-ci entièrement copié, au lieu de signaler comme endommagé un fichier à moitié copié. Ce peut être le même dossier que vos téléchargements : un .torrent enregistré par le navigateur est ajouté tout seul, mais pas un .torrent situé dans vos propres téléchargements. Si le dossier est déconnecté, cela est consigné dans le journal. Le réglage s’appelle « Ajouter les fichiers .torrent d’un dossier ».
- Les noms par défaut des catégories suivent la langue, et leurs dossiers ne changent plus : après un changement de langue, « Films » mène au même dossier qu’avant. Les catégories que vous avez renommées restent telles quelles.
- L’indication après un déplacement raté explique comment réessayer dans ce cas précis : avec l’élément de menu « Déplacer vers le dossier de destination » ou en choisissant à nouveau la catégorie.
- Dans la fenêtre d’importation, « Vérifier à nouveau » ne décoche plus vos cases.
- Un torrent démarré de force dans uTorrent arrive en cours d’exécution. Un torrent inachevé de qBittorrent en gestion automatique sait où se déplacer une fois terminé.

## 0.6.3

Finitions après 0.6.1 et 0.6.2 : des messages clairs et de petites corrections.

- Les erreurs de téléchargement par lien et de déplacement de fichiers sont désormais dans la langue de l’application : « le site a répondu par l’erreur 404 », « le fichier est trop volumineux », « le dossier contient déjà des fichiers portant les mêmes noms », « le disque est plein » et d’autres.
- Si le déplacement d’un torrent terminé hors du dossier temporaire a échoué, vous pouvez réessayer : « Déplacer vers le dossier de destination » dans le menu du torrent.
- Un lien magnet placé dans le dossier temporaire ne part plus trop tôt vers le dossier de destination, mais seulement une fois le téléchargement terminé. Si aucune catégorie n’a été trouvée pour lui, les fichiers terminés vont dans le dossier que montrait la fenêtre d’ajout.
- La fenêtre d’ajout ne retient qu’un dossier que vous avez choisi vous-même : le dossier d’une catégorie n’est plus proposé pour « Sans catégorie ».
- La fenêtre d’ajout par lien affiche le nom du torrent et le site au lieu d’un nom de fichier interne.
- La recherche de qBittorrent et d’uTorrent se fait en arrière-plan : la fenêtre ne se fige pas, même si les dossiers de l’ancien programme sont sur un disque déconnecté. Le récapitulatif dit honnêtement quand rien de nouveau n’a été importé.
- Un torrent importé d’uTorrent puis mis en pause ou relancé pendant sa vérification ne se met plus en pause tout seul.
- Les liens magnet de qBittorrent respectent le réglage « Mettre dans un dossier à part ».

## 0.6.2

Rapatriez vos torrents depuis d’autres programmes : depuis qBittorrent et uTorrent en une seule fois, sans rien retélécharger. Et ajoutez un .torrent en collant simplement un lien vers lui.

- « Importer depuis un autre programme… » dans le menu de l’engrenage : l’application trouve les torrents de qBittorrent, uTorrent et BitTorrent sur cet ordinateur et les affiche dans une liste avec des cases à cocher. Les fichiers restent où ils sont ; les dossiers, la pause, le choix des fichiers et les catégories suivent avec les torrents. Les torrents de qBittorrent sont prêts tout de suite, sans revérification ; ceux d’uTorrent après la vérification de leurs fichiers.
- Fermez l’ancien programme avant d’importer les torrents : Sparrow Torrent vous le demande lui-même. Rien n’est modifié ni supprimé dans ses données : retirez-y les torrents vous-même une fois sûr que tout est en place.
- Au premier lancement, Sparrow Torrent demande une seule fois s’il faut importer les torrents trouvés. Si vous refusez, il ne redemande plus ; l’entrée du menu reste.
- « Partager jusqu’à… » compte à partir du moment de l’importation : les torrents qui ont beaucoup partagé dans l’ancien programme ne s’arrêtent pas aussitôt.
- Le bouton « Par lien » (anciennement « Lien magnet ») accepte aussi bien un lien magnet que l’adresse d’un fichier .torrent (http:// ou https://). Vous pouvez aussi faire glisser un lien du navigateur sur la fenêtre. L’application ne télécharge que ce fichier, et par le même chemin que les torrents : avec « Masquer mon adresse », via le proxy ou uniquement via le VPN.
- Les sites qui demandent une connexion renvoient, pour un lien ouvert sans connexion, la page de connexion et non le torrent, et l’application le dit. Téléchargez ce .torrent dans le navigateur et ouvrez-le par un double-clic.

## 0.6.1

De l’ordre dans vos fichiers : les films, la musique, les programmes et les livres se rangent tout seuls dans leurs dossiers.

- Catégories : « Films », « Musique », « Programmes », « Livres » et « Divers », chacune avec son propre dossier à l’intérieur du dossier de téléchargement. Dans la fenêtre d’ajout, l’application suggère une catégorie d’après le contenu du torrent (selon les fichiers qui occupent le plus de place), et les fichiers sont téléchargés directement dans son dossier. Vous pouvez changer la suggestion ou choisir vous-même un dossier : le torrent sera alors téléchargé là.
- Le contenu d’un lien magnet n’est pas encore connu, c’est pourquoi « Décider automatiquement » est choisi par défaut : la catégorie est déterminée quand les informations du torrent arrivent.
- Les catégories sont à gauche, sous les filtres, avec le nombre de torrents. Vous pouvez changer la catégorie d’un torrent dans son menu : les fichiers téléchargés sont déplacés dans le dossier de la nouvelle catégorie. Si des fichiers portant les mêmes noms s’y trouvent déjà, l’application n’y touche pas et signale que le déplacement a échoué.
- Vos propres catégories, leurs noms et leurs dossiers sont dans « Paramètres → Catégories ».
- « Pendant le téléchargement, garder les fichiers dans un dossier » : ce qui n’est pas terminé reste dans un dossier à part, et l’application déplace ce qui est terminé dans le dossier de la catégorie.
- « Ajouter les fichiers .torrent d’un dossier » : un nouveau .torrent qui apparaît dans le dossier choisi est ajouté tout seul, sans fenêtre, avec la catégorie suggérée. Le fichier ajouté est renommé en « .torrent.added » pour ne pas être ajouté deux fois.

## 0.6.0

Vous pouvez partager vos fichiers avec des amis de façon que seule la personne qui a le lien puisse les récupérer. Et l’ordinateur ne se met plus en veille en plein téléchargement, et il peut s’éteindre tout seul quand tout est téléchargé.

- « Partager… » dans la barre d’outils et dans le menu de l’engrenage : choisissez un fichier ou un dossier, l’application en fait un torrent, commence à le partager et vous donne un lien pour un ami. Un tel torrent n’est annoncé nulle part : ni dans la recherche de pairs, ni aux trackers, ni sur le réseau local. Seule la personne à qui vous avez donné le lien peut donc trouver et télécharger les fichiers. Votre ami l’ouvre dans Sparrow Torrent et se connecte directement à vous.
- Pour que votre ami puisse se connecter, votre ordinateur doit être joignable depuis internet : il s’agit en général de la redirection de port sur le routeur (UPnP), activée par défaut. La fenêtre « Partager avec des amis » indique si le port a pu être ouvert. Si votre fournisseur change votre adresse, il faut copier de nouveau le lien : « Copier le lien pour un ami » dans le menu du torrent. En mode « Via un proxy », le partage est impossible.
- Supprimer votre propre partage ne supprime pas vos fichiers : ce sont les originaux.
- « Empêcher la mise en veille de l’ordinateur pendant les téléchargements » dans « Paramètres → Général », activé par défaut. Le partage et les torrents en pause n’empêchent pas la mise en veille.
- « Éteindre l’ordinateur quand tout est téléchargé » dans le menu de l’engrenage et dans la zone de notification. Quand tout est terminé, une fenêtre lance un compte à rebours de 60 secondes avec un bouton « Annuler ». Les torrents mis en pause parce que le VPN a disparu retardent l’extinction.
- Quand un lien magnet n’a qu’une seule source, l’application s’y reconnecte au bout de 10 secondes au lieu d’une minute.

## 0.5.2

Les torrents gênent moins : un mode discret pour quand vous avez besoin d’internet, un partage aussi longtemps que vous le décidez, et un film que l’on peut regarder sans attendre la fin du téléchargement.

- Mode discret : une tortue en bas de la fenêtre, à côté des vitesses. Tant qu’elle est activée, les limites discrètes s’appliquent (par défaut 1 Mo/s en téléchargement, 205 Ko/s en envoi). Dans « Paramètres → Vitesse », vous pouvez les modifier et activer un horaire : heure et jours de la semaine, par exemple en semaine de 9 h à 18 h. Un clic sur la tortue vaut jusqu’au prochain changement de l’horaire.
- « Partager jusqu’à… » dans « Paramètres → Général » : sans limite (comme avant), jusqu’à avoir partagé autant, 24 heures ou 7 jours. Ensuite, le torrent se met en pause avec « Partage terminé » ou est retiré de la liste ; les fichiers restent. Un torrent peut avoir sa propre valeur dans son menu. « Reprendre » sur un tel torrent lève la limite, tandis que « Tout reprendre » n’y touche pas.
- « Regarder pendant le téléchargement » dans le menu du torrent et dans l’onglet « Fichiers » (clic droit sur un fichier vidéo). Le fichier se télécharge dans l’ordre, le début et la fin d’abord. Quand le début est prêt, la carte affiche « Prêt à regarder », et le bouton « Regarder » ouvre le fichier dans votre lecteur. Si le téléchargement est plus lent que la lecture, le lecteur s’arrêtera et attendra.

## 0.5.1

Vous pouvez désormais masquer votre adresse aux autres pairs et aux trackers : via un VPN ou via un proxy SOCKS5. Par défaut, tout fonctionne comme avant ; cela s’active dans « Paramètres → Avancé → Masquer mon adresse ».

- « Via le VPN » : choisissez la connexion VPN dans la liste de Windows. Les torrents ne fonctionnent que par elle. Si le VPN se coupe, tous les torrents se mettent en pause et rien ne passe en dehors du VPN. Quand il revient, exactement les torrents qui étaient actifs reprennent, même si l’application a été redémarrée. En bas de la fenêtre s’affiche « Via le VPN » ou « VPN déconnecté — torrents en pause ».
- « Via un proxy SOCKS5 » : adresse, port, identifiant et mot de passe. Le mot de passe est stocké chiffré par Windows. Le bouton « Vérifier » et la vérification après l’enregistrement indiquent si le proxy fonctionne. Si le proxy ne laisse pas passer l’UDP, les torrents sans trackers ne trouveront pas de pairs : pour la pleine vitesse, un VPN vaut mieux.
- Tant que votre adresse est masquée, UPnP et la recherche de pairs sur le réseau local sont désactivés : ils pourraient révéler l’adresse.
- Le « Mode anonyme » ne communique pas aux pairs et aux trackers le nom et la version de l’application. Il ne masque pas l’adresse et est désactivé par défaut.
- Les mises à jour sont toujours vérifiées directement sur GitHub.

## 0.5.0

Les programmes présents dans les torrents ne sont plus téléchargés d’eux-mêmes : un faux « film » ne peut plus glisser un programme nuisible sur votre ordinateur.

- Si un torrent contient des programmes (`.exe`, `.msi`, `.bat`, raccourcis `.lnk` et autres), ils ne sont pas téléchargés par défaut. Dans la fenêtre d’ajout, une barre jaune au-dessus de la liste des fichiers nomme ces fichiers et propose un bouton « Les télécharger aussi » : si vous voulez un jeu ou un installateur, un clic suffit.
- Pour un lien magnet, la liste des fichiers arrive plus tard. Les programmes sont décochés dès qu’elle arrive, et une notification apparaît dans la zone de notification : cliquez dessus pour ouvrir l’onglet « Fichiers » de ce torrent. Un torrent qui ne contient que des programmes est mis en pause.
- Les fichiers qui se font passer pour autre chose (`film.mp4.exe`, inversion cachée des lettres dans le nom, nombreux espaces avant l’extension) sont affichés en rouge. Ni « Les télécharger aussi » ni la case d’un dossier ne les activent : seulement la case du fichier lui-même.
- Chaque fichier téléchargé reçoit la même marque « provenant d’Internet » que les fichiers d’un navigateur. Windows demande confirmation avant de lancer un programme, et Word et Excel ouvrent le document en mode protégé. Sur les versions allégées de Windows sans SmartScreen, cette question peut ne pas apparaître : ce sont alors les cases décochées qui vous protègent.
- Les torrents déjà présents dans votre liste ne changent pas.
- « À propos », la liste des applications de Windows et les propriétés du fichier de l’application indiquent maintenant l’auteur : Fazilbek (Fazilbek-dev).

## 0.4.1

Le fichier de l’application s’appelle désormais `SparrowTorrent.exe`, et son dossier « Sparrow Torrent ». La mise à jour déplace tout toute seule : vos téléchargements et paramètres sont conservés.

- L’application s’installe dans le dossier « Sparrow Torrent », à côté de l’ancien dossier « TorrentClient », et les fichiers de l’ancienne version en sont supprimés. Si vous avez choisi vous-même un dossier portant un autre nom, l’application y reste.
- Au premier lancement, vos téléchargements et paramètres passent de `%APPDATA%\TorrentClient` à `%APPDATA%\SparrowTorrent`.
- L’ouverture des fichiers .torrent et des liens magnet, ainsi que l’icône épinglée dans la barre des tâches, passent au nouveau fichier.
- Windows peut demander une fois s’il faut autoriser `SparrowTorrent.exe` à accéder au réseau (pare-feu). Autorisez-le : ainsi, d’autres pairs pourront se connecter à vous.
- Le projet sur GitHub s’appelle désormais [SparrowTorrent](https://github.com/Fazilbek-dev/SparrowTorrent). Les anciens liens fonctionnent toujours.
- L’icône d’engrenage est exactement au centre de son bouton.

## 0.4.0

L’application s’appelle désormais Sparrow Torrent (auparavant « Vorobey »). Les fichiers, les dossiers, `TorrentClient.exe` et le programme d’installation s’appellent toujours `TorrentClient` : la mise à jour fonctionne comme d’habitude, et vos téléchargements et paramètres sont conservés.

- L’application parle 11 langues : English, Русский, Español, Português (Brasil), Français, Deutsch, Türkçe, Українська, O‘zbekcha, 简体中文, 日本語. Choisissez-la dans « Paramètres → Apparence → Langue » ; elle change dès que vous cliquez sur « Enregistrer », sans redémarrage.
- « Comme Windows » prend la langue de Windows, ou l’anglais si l’application ne l’a pas. Après une mise à jour depuis la 0.3.x, l’application reste en russe jusqu’à ce que vous choisissiez une autre langue.
- Les nombres, les tailles, la vitesse et la durée suivent les règles de la langue choisie : par exemple « 0,12× » et « Mo/s » en français, « 0.12× » et « MB/s » en anglais.
- À partir de la prochaine mise à jour, la fenêtre « Mise à jour disponible » affiche les nouveautés dans la langue de l’application.
- Le programme d’installation parle la langue de Windows (9 langues ; avec Windows en ouzbek ou en chinois, il est en anglais). Le menu Démarrer et le bureau n’ont plus qu’un raccourci « Sparrow Torrent » : les anciens sont supprimés.
- Si le lecteur n’a pas de Corbeille, le bouton de suppression des fichiers indique maintenant clairement « Supprimer définitivement ».

## 0.3.1

- La fenêtre ne se fige plus quand le dossier de téléchargement se trouve sur un lecteur réseau déconnecté : l’espace libre est maintenant vérifié en arrière-plan.
- Ajouter un lien magnet dans un dossier d’un lecteur réseau ne bloque plus la fenêtre non plus.
- Tant que la fenêtre est réduite, la barre du bas n’est plus mise à jour pour rien. Quand on rouvre la fenêtre, elle affiche tout de suite des données à jour.

## 0.3.0

Le programme s’appelle désormais « Vorobey » (« moineau » en russe). Les fichiers, les dossiers, `TorrentClient.exe` et le programme d’installation s’appellent toujours `TorrentClient` : la mise à jour depuis la 0.2.1 fonctionne comme d’habitude, et les téléchargements et les paramètres sont conservés.

- Nouveau nom et nouvelle icône.
- Nouvel aspect : les torrents s’affichent sous forme de cartes, avec des filtres à gauche et une barre d’état en bas. Le menu de la fenêtre est remplacé par un bouton en forme d’engrenage : « Paramètres », « Rechercher des mises à jour », « À propos », « Quitter ».
- Thèmes « Sombre », « Clair » et « Comme Windows », cinq couleurs d’accent, taille du texte « Normale » ou « Grande ». Les paramètres sont répartis en sections, et l’apparence change aussitôt.
- La fenêtre retient sa taille, sa position et son écran.
- Des états clairs au lieu de termes techniques : ce qui arrive au torrent et quoi faire s’il s’est arrêté.
- La vitesse s’affiche en Mo/s (octets) et environ en Mbit/s (bits). Le temps restant inclut les secondes.
- Au lieu d’un simple « ratio », la carte indique « Envoyé : 0,12× du volume téléchargé ». Cela ne compte que sur les trackers privés.
- Priorité du torrent : « Haute » obtient tout de suite une place dans les téléchargements, et le plus bas de ceux qui téléchargent attend dans la file et affiche « Reprendra après “…” ». Les torrents en pause ne sont pas concernés. La priorité n’accélère rien : elle décide qui télécharge maintenant.
- Priorité des fichiers : « Haute », « Normale », « Basse », « Ne pas télécharger ». Décocher un fichier veut dire « Ne pas télécharger ».
- Case « Mettre dans un dossier à part » dans la fenêtre d’ajout (mémorisée) et dans « Paramètres → Général ». Cochée par défaut ; les torrents d’un seul fichier ont aussi leur dossier.
- L’espace libre sur le disque s’affiche dans la fenêtre d’ajout et dans la barre d’état.
- Sur une carte d’erreur, le bouton « Choisir un autre dossier » ne déplace rien : le torrent cherche dans le nouveau dossier et vérifie à nouveau les fichiers.

## 0.2.1

- Corrigé : la recherche de mises à jour pouvait répondre « pas de connexion à GitHub » quand trop de requêtes à l’API de GitHub venaient de votre adresse (VPN, adresse partagée du fournisseur). Le programme lit maintenant les informations de la version directement dans ses fichiers, sans l’API.

## 0.2.0

- Mise à jour du programme depuis le menu « Aide → Rechercher des mises à jour » ; la recherche automatique est une case dans les paramètres (désactivée par défaut).

## 0.1.0

- Première version.
