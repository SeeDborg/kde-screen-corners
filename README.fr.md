# kde-screen-corners

**Des coins d'écran arrondis pour KDE Plasma.**

[English](README.md)

![Avant / après](screenshots/before-after.png)

GNOME a depuis longtemps l'extension *Rounded Corners*. KDE Plasma n'avait aucun équivalent maintenu : `kde-screen-corners` comble ce manque. Il dessine un petit masque noir en quart de cercle dans chaque coin de chaque écran, pour donner l'impression d'une dalle aux bords arrondis, comme sur un téléphone ou un ordinateur portable récent.

C'est un **effet de bureau KWin** : il tourne à l'intérieur du gestionnaire de fenêtres de Plasma et s'active, se désactive et se règle dans *Configuration du système > Gestion des fenêtres > Effets de bureau*, comme n'importe quel autre effet.

## Fonctionnalités

- Arrondit les 4 coins de **tous les écrans**, ou seulement de ceux que tu choisis
- Suit le **branchement et le débranchement** d'écrans
- **Transparent aux clics** : les coins ne gênent jamais la souris
- Dessiné **par-dessus tout**, vidéos et jeux en plein écran compris
- **Rayon** et **couleur** réglables, appliqués dès que tu cliques sur OK, sans rien taper
- Activé ou non **pour chaque utilisateur**
- **Rien d'autre à installer que l'effet** : pas de Python, pas de bibliothèque, rien à compiler, donc les mises à jour de Plasma ne le cassent pas
- Fenêtre de réglages en français et en anglais

## Prérequis

KDE Plasma 6.

## Installation

### Depuis une version publiée

1. Télécharge `kde-screen-corners-<version>.tar.gz` depuis la [dernière version](https://github.com/SeeDborg/kde-screen-corners/releases/latest).
2. Installe-le :

   ```bash
   kpackagetool6 --type KWin/Effect --install kde-screen-corners-*.tar.gz
   ```

3. Ouvre *Configuration du système > Gestion des fenêtres > Effets de bureau*, coche **Coins d'écran arrondis** (section *Apparence*) puis clique sur **Appliquer**.

### Depuis les sources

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
  # color = "black";          # "very-dark-gray", "dark-gray", "white"
  # screens = [ 1 ];           # 1 = écran principal ; vide = tous les écrans
  # enabledByDefault = true;   # activé pour tous les utilisateurs
};
```

Les options sont des **valeurs par défaut pour tous les utilisateurs** (écrites dans `/etc/xdg/kwinrc`) : chacun peut encore les modifier, ou désactiver l'effet, dans la Configuration du système.

### NixOS / GLF OS (sans flake)

```nix
let
  kde-screen-corners = builtins.fetchTarball {
    url = "https://github.com/SeeDborg/kde-screen-corners/archive/refs/tags/v2.0.1.tar.gz";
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

Puis coche-le dans *Configuration du système > Gestion des fenêtres > Effets de bureau*.

## Réglages

*Configuration du système > Gestion des fenêtres > Effets de bureau*, puis le bouton de réglages à côté de **Coins d'écran arrondis** :

- **Rayon**, en pixels (de 1 à 60, 10 par défaut), avec un curseur
- **Couleur** : noir, gris très foncé, gris foncé ou blanc
- **Écrans** : une case par écran. L'écran 1 est ton écran principal, les autres suivent l'ordre défini dans la *Configuration de l'affichage* (au-delà du quatrième, les écrans sont toujours arrondis).

Les changements s'appliquent dès que tu cliques sur **OK** ou **Appliquer**.

## Fonctionnement

L'effet ne prend jamais la main sur l'écran comme le font la Vue d'ensemble ou le Cube : pour chaque écran, il crée quatre minuscules fenêtres transparentes, une par coin, et dessine dans chacune *un carré moins un quart de disque*. KWin place ces fenêtres sur sa couche la plus haute et, comme elles sont marquées transparentes aux clics, la souris passe au travers. Désactiver l'effet les supprime.

## Mettre à jour

Depuis la **2.0.0**, qui était un *script* KWin : `./install.sh` la supprime automatiquement. Sinon, décoche-la dans *Scripts KWin*, supprime-la, puis installe la 2.0.1.

Depuis la **1.x**

(un programme Python séparé), désinstalle-la d'abord :

- `.deb` / `.rpm` : `sudo apt remove kde-screen-corners` ou `sudo dnf remove kde-screen-corners`
- `install.sh` de la 1.x : supprime `~/.local/bin/kde-screen-corners*`, `~/.config/autostart/kde-screen-corners.desktop` et `~/.local/share/applications/kde-screen-corners-settings.desktop`
- NixOS : le module garde son nom, mais les options `users` et `autoExclude` n'existent plus

La version Python est conservée sur la [branche `python`](https://github.com/SeeDborg/kde-screen-corners/tree/python). Elle utilise le protocole wlr-layer-shell, elle pourrait donc aussi fonctionner sur d'autres bureaux Wayland ; elle n'est plus maintenue.

## Construire le paquet

```bash
tools/build-package.sh   # -> dist/kde-screen-corners-<version>.tar.gz
```

Une action GitHub le construit et l'attache à chaque Release publiée.

## Licence

[GPL-3.0-or-later](LICENSE) © SeeDborg
