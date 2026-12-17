# kde-screen-corners

**Des coins d'écran arrondis pour KDE Plasma sous Wayland.**

[English](README.md)

![Avant / après](screenshots/before-after.png)

GNOME a depuis longtemps l'extension *Rounded Corners*. KDE Plasma n'avait aucun équivalent maintenu pour Wayland : `kde-screen-corners` comble ce manque. Il dessine un petit masque noir en quart de cercle dans chaque coin de chaque écran, pour donner l'impression d'une dalle aux bords arrondis, comme sur un téléphone ou un ordinateur portable récent.

## Fonctionnalités

- Arrondit les 4 coins de **tous les écrans**, ou seulement de ceux que tu choisis
- Suit le **branchement et le débranchement** d'écrans pendant la session
- **Transparent aux clics** : les coins ne gênent jamais la souris
- Une **fenêtre de réglages** : rayon, couleur, écrans, démarrage automatique, avec un aperçu dessiné sur une miniature de **ton propre fond d'écran**
- Les changements s'appliquent **instantanément**, sans redémarrage
- Compatible avec l'effet de fenêtres [KDE Rounded Corners](https://github.com/matinlotfali/KDE-Rounded-Corners), avec **exclusion automatique** (voir plus bas)
- Léger : un petit programme Python, aucun plugin KWin à recompiler après les mises à jour de Plasma

## Prérequis

- KDE Plasma 6 en session **Wayland** (utilise le protocole `wlr-layer-shell` géré par KWin)
- Python 3, PyGObject, pycairo, GTK 3, gtk-layer-shell
- PyQt6, pour la fenêtre de réglages (facultatif : les coins fonctionnent sans)

## Installation

### NixOS / GLF OS (flake)

```nix
# flake.nix
inputs.kde-screen-corners.url = "github:SeeDborg/kde-screen-corners";

# dans tes modules NixOS
imports = [ inputs.kde-screen-corners.nixosModules.default ];

programs.kde-screen-corners = {
  enable = true;
  radius = 10;               # en pixels
  # color = "black";
  # monitors = [ "Dell" ];   # vide = tous les écrans
  # users = [ "alice" ];     # vide = tous les utilisateurs
};
```

Lance ton rebuild, puis déconnecte-toi et reconnecte-toi. Les options du module sont des **valeurs par défaut pour tout le système** (écrites dans `/etc/xdg/kde-screen-corners.conf`) : chaque utilisateur peut encore les ajuster dans la fenêtre de réglages.

### NixOS / GLF OS (sans flake)

Clone le dépôt, puis importe directement le module :

```nix
imports = [ /chemin/vers/kde-screen-corners/nix/module.nix ];
programs.kde-screen-corners.enable = true;
```

### Debian, Ubuntu, KDE neon, Kubuntu, PikaOS (.deb)

Télécharge `kde-screen-corners_<version>_all.deb` depuis la [dernière version](https://github.com/SeeDborg/kde-screen-corners/releases/latest), puis :

```bash
sudo apt install ./kde-screen-corners_*_all.deb
```

apt installe les dépendances. Déconnecte-toi puis reconnecte-toi (ou lance `kde-screen-corners &`).

### Fedora, openSUSE (.rpm)

Télécharge `kde-screen-corners-<version>-1.noarch.rpm` depuis la [dernière version](https://github.com/SeeDborg/kde-screen-corners/releases/latest), puis :

```bash
sudo dnf install ./kde-screen-corners-*.noarch.rpm      # Fedora
sudo zypper install ./kde-screen-corners-*.noarch.rpm   # openSUSE
```

### Arch Linux, CachyOS, Manjaro (AUR)

```bash
yay -S kde-screen-corners   # ou paru
```

### Autres distributions (installation pour ton utilisateur)

```bash
git clone https://github.com/SeeDborg/kde-screen-corners
cd kde-screen-corners
./install.sh
```

Le script vérifie les dépendances, installe le programme dans `~/.local/bin`, l'ajoute au démarrage automatique de ta session et le lance. Pour le retirer : `./install.sh uninstall`.

## Fenêtre de réglages

Ouvre **KDE Screen Corners** depuis le menu des applications (ou lance `kde-screen-corners-settings`) :

- Curseur de **rayon** et choix de la **couleur**, avec un aperçu sur une miniature de ton fond d'écran Plasma ; les vrais coins suivent pendant que tu bouges le curseur
- Une case à cocher par **écran**
- **Lancement automatique** à l'ouverture de session
- Bouton **Démarrer / Arrêter** et état actuel

Chaque changement est enregistré immédiatement dans `~/.config/kde-screen-corners.conf`.

## Fichier de configuration

Les réglages sont lus dans ces fichiers, les derniers l'emportant sur les premiers :

1. `/etc/xdg/kde-screen-corners.conf` : valeurs par défaut pour tout le système (écrites par le module NixOS, par exemple)
2. `~/.config/kde-screen-corners.conf` : tes réglages (écrits par la fenêtre de réglages)

```ini
[General]
radius = 10
color = black
monitors =
auto_exclude = true
```

Le programme **recharge le fichier dès qu'il change** : tu peux donc aussi le modifier à la main. Un exemple commenté se trouve dans [`kde-screen-corners.conf.example`](kde-screen-corners.conf.example).

### Ligne de commande

Les options de la ligne de commande sont prioritaires sur les fichiers :

```
kde-screen-corners [-r RAYON] [-c COULEUR] [-m ÉCRANS] [--no-auto-exclude]
kde-screen-corners --list-monitors [--json]
kde-screen-corners --status      # "running" / "stopped"
kde-screen-corners --quit        # arrête l'instance en cours
```

**Astuce :** pour trouver le bon rayon, teste d'abord en rouge : `kde-screen-corners -r 30 -c red`.

### Seulement certains écrans

`monitors` est une liste séparée par des virgules, comparée (sans tenir compte des majuscules) au fabricant et au modèle de chaque écran. Pour les voir : `kde-screen-corners --list-monitors`.

```
0: Dell Inc. DELL U2720Q  (3840x2160 at 0,0, scale 2)
1: XGIMI Horizon  (1920x1080 at 3840,0, scale 1)
```

`monitors = Dell` n'arrondit que le premier écran.

## Avec KDE Rounded Corners

L'effet KWin [KDE Rounded Corners](https://github.com/matinlotfali/KDE-Rounded-Corners) arrondit les *fenêtres*, y compris les petits masques de ce programme. Résultat : un minuscule point non couvert dans chaque coin de l'écran.

Quand cet effet est installé, `kde-screen-corners` s'ajoute tout seul à sa liste d'exclusions au démarrage (il y apparaît sous le nom `python3.x`). Mets `auto_exclude = false` pour gérer ça toi-même dans *Configuration du système → Effets de bureau → Rounded Corners → Inclusions & Exclusions*.

## Limites connues

- Les coins s'affichent aussi par-dessus les **jeux et vidéos en plein écran**. C'est voulu (c'est un effet d'écran), mais tu peux le couper pour jouer depuis la fenêtre de réglages ou avec `kde-screen-corners --quit`.
- **GNOME n'est pas pris en charge** : son compositeur ne gère pas layer-shell. Utilise plutôt l'extension GNOME [Rounded Corners](https://extensions.gnome.org/extension/1514/rounded-corners/).
- **Les sessions X11 ne sont pas prises en charge.**

## Fonctionnement

Pour chaque coin de chaque écran choisi, le programme crée une minuscule surface transparente sur la couche `overlay` de `wlr-layer-shell`, ancrée dans ce coin, avec une zone de clic vide (les clics passent au travers). Il y peint *un carré moins un disque* dans la couleur choisie. Un `Gtk.Application` garantit qu'une seule instance tourne.

## Construire les paquets

```bash
packaging/build-deb.sh   # -> dist/kde-screen-corners_<version>_all.deb
packaging/build-rpm.sh   # -> dist/kde-screen-corners-<version>-1.noarch.rpm (rpmbuild requis)
```

Une action GitHub construit les deux et les attache à chaque Release publiée.

## Licence

[GPL-3.0-or-later](LICENSE) © SeeDborg
