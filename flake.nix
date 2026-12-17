{
  description = "Rounded screen corners for KDE Plasma (KWin desktop effect)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAllSystems (pkgs: rec {
        kde-screen-corners = pkgs.callPackage ./nix/package.nix { };
        default = kde-screen-corners;
      });

      nixosModules = rec {
        kde-screen-corners = ./nix/module.nix;
        default = kde-screen-corners;
      };

      formatter = forAllSystems (pkgs: pkgs.nixfmt);
    };
}
