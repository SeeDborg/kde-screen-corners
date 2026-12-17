# kde-screen-corners

**Des coins d'écran arrondis pour KDE Plasma.**

[English](README.md)

![Avant / après](screenshots/before-after.png)

GNOME a depuis longtemps l'extension *Rounded Corners*. KDE Plasma n'avait aucun équivalent maintenu : `kde-screen-corners` comble ce manque. Il dessine un petit masque noir en quart de cercle dans chaque coin de chaque écran, pour donner l'impression d'une dalle aux bords arrondis, comme sur un téléphone ou un ordinateur portable récent.

C'est un **script KWin** : il tourne à l'intérieur du gestionnaire de fenêtres de Plasma et se gère depuis la Configuration du système, comme n'importe quel autre script KWin.

## Fonctionnalités

- Arrondit les 4 coins de **tous les écrans**, ou seulement de ceux que tu choisis
- Suit le **branchement et le débranchement** d'écrans
- **Transparent aux clics** : les coins ne gênent jamais la souris
- Dessiné **par-dessus tout**, vidéos et jeux en plein écran compris
- **Rayon** et **couleur** réglables, appliqués dès que tu cliques sur OK
- Activé ou non **pour chaque utilisateur**
- **Rien d'autre à installer que le script** : pas de Python, pas de bibliothèque, rien à compiler, donc les mises à jour de Plasma ne le cassent pas
- Fenêtre de réglages en français et en anglais

## Prérequis

KDE Plasma 6.

## Installation

### Depuis la Configuration du système

1. Télécharge `kde-screen-corners-<version>.kwinscript` depuis la [dernière version](https://github.com/SeeDborg/kde-screen-corners/releases/latest).
2. Ouvre *Configuration du système > Gestion des fenêtres > Scripts KWin*, clique sur **Installer depuis un fichier…** et choisis le fichier.
3. Coche **Coins d'écran arrondis** puis clique sur **Appliquer**.

### En ligne de commande

```bash
git clone https://github.com/SeeDborg/kde-screen-corners
cd kde-screen-corners
./install.sh            # installe et active
./install.sh remove     # désactive et désinstalle
```

### NixOS / GLF OS (flake)

```nix
# flake.nix
inputs.kde-screen-corners.url = "github:SeeDborg/kde-screen-corners";

# dans tes modules NixOS
imports = [ inputs.kde-screen-corners.nixosModules.default ];

programs.kde-screen-corners = {
  enable = true;
  radius = 10;                 # en pixels
  # color = "black";
  # monitors = [ "DP-1" ];     # vide = tous les écrans
  # enabledByDefault = true;   # activé pour tous les utilisateurs
};
```

Les options sont des **valeurs par défaut pour tous les utilisateurs** (écrites dans `/etc/xdg/kwinrc`) : chacun peut encore les modifier, ou désactiver le script, dans la Configuration du système.

### NixOS / GLF OS (sans flake)

```nix
let
  kde-screen-corners = builtins.fetchTarball {
    url = "https://github.com/SeeDborg/kde-screen-corners/archive/refs/tags/v2.0.0.tar.gz";
    sha256 = "…";  # nix-prefetch-url --unpack <url>
  };
in
{
  imports = [ "${kde-screen-corners}/nix/module.nix" ];
  programs.kde-screen-corners.enable = true;
}
```

### Arch Linux, CachyOS, Manjaro (AUR)

```bash
yay -S kde-screen-corners   # ou paru
```

Puis coche-le dans *Configuration du système > Gestion des fenêtres > Scripts KWin*.

## Réglages

*Configuration du système > Gestion des fenêtres > Scripts KWin*, puis le bouton de réglages à côté de **Coins d'écran arrondis** :

- **Rayon**, en pixels (de 1 à 60, 10 par défaut)
- **Couleur** : un nom ou un code de couleur (`black`, `#202020`…)
- **Écrans** : liste séparée par des virgules de noms de sorties (`DP-1`, `HDMI-A-1`…), de fabricants ou de modèles. Vide = tous les écrans.

Les changements s'appliquent dès que tu cliques sur **OK** ou **Appliquer**.

## Fonctionnement

Pour chaque écran, le script crée quatre minuscules fenêtres transparentes, une par coin, et dessine dans chacune *un carré moins un quart de disque*. KWin place les fenêtres créées par les scripts sur sa couche la plus haute et, comme elles sont marquées transparentes aux clics, la souris passe au travers.

KWin ne prévient pas les scripts quand leurs réglages changent. Le script demande donc à KWin de relire sa configuration toutes les deux secondes, mais uniquement pendant que la Configuration du système est ouverte (et une dernière fois à sa fermeture). Le reste du temps, il ne fait rien.

## Passer de la 1.x à la 2.0

La version 1.x était un programme Python séparé. Désinstalle-la avant d'installer la 2.0 :

- `.deb` / `.rpm` : `sudo apt remove kde-screen-corners` ou `sudo dnf remove kde-screen-corners`
- `install.sh` de la 1.x : supprime `~/.local/bin/kde-screen-corners*`, `~/.config/autostart/kde-screen-corners.desktop` et `~/.local/share/applications/kde-screen-corners-settings.desktop`
- NixOS : le module garde son nom, mais les options `users` et `autoExclude` n'existent plus

La version Python est conservée sur la [branche `python`](https://github.com/SeeDborg/kde-screen-corners/tree/python). Elle utilise le protocole wlr-layer-shell, elle pourrait donc aussi fonctionner sur d'autres bureaux Wayland ; elle n'est plus maintenue.

## Construire le .kwinscript

```bash
tools/build-kwinscript.sh   # -> dist/kde-screen-corners-<version>.kwinscript
```

Une action GitHub le construit et l'attache à chaque Release publiée.

## Licence

[GPL-3.0-or-later](LICENSE) © SeeDborg
