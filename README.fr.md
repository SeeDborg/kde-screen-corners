# kde-screen-corners

**Des coins d'écran arrondis pour KDE Plasma sous Wayland.**

[English](README.md)

![Avant / après](screenshots/before-after.png)

GNOME a depuis longtemps l'extension *Rounded Corners*. KDE Plasma n'avait aucun équivalent maintenu pour Wayland : `kde-screen-corners` comble ce manque. Il dessine un petit masque noir en quart de cercle dans chaque coin de chaque écran, pour donner l'impression d'une dalle aux bords arrondis, comme sur un téléphone ou un ordinateur portable récent.

## Fonctionnalités

- Arrondit les 4 coins de **tous les écrans**, ou seulement de ceux que tu choisis
- Suit le **branchement et le débranchement** d'écrans pendant la session
- **Transparent aux clics** : les coins ne gênent jamais la souris
- **Rayon** et **couleur** réglables, par fichier de configuration ou en ligne de commande
- Compatible avec l'effet de fenêtres [KDE Rounded Corners](https://github.com/matinlotfali/KDE-Rounded-Corners), avec **exclusion automatique** (voir plus bas)
- Léger : un petit programme Python, aucun plugin KWin à recompiler après les mises à jour de Plasma

## Prérequis

- KDE Plasma 6 en session **Wayland** (utilise le protocole `wlr-layer-shell` géré par KWin)
- Python 3, PyGObject, pycairo, GTK 3, gtk-layer-shell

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

Lance ton rebuild, puis déconnecte-toi et reconnecte-toi.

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

## Configuration

Les réglages sont dans `~/.config/kde-screen-corners.conf` (exemple dans [`kde-screen-corners.conf.example`](kde-screen-corners.conf.example)) :

```ini
[General]
radius = 10
color = black
monitors =
auto_exclude = true
```

Les options de la ligne de commande sont prioritaires sur le fichier :

```
kde-screen-corners [-r RAYON] [-c COULEUR] [-m ÉCRANS] [--no-auto-exclude]
kde-screen-corners --list-monitors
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

- Les coins s'affichent aussi par-dessus les **jeux et vidéos en plein écran**. C'est voulu (c'est un effet d'écran), mais tu peux préférer le couper pour jouer : `pkill -f kde-screen-corners`.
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
