{
  config,
  lib,
  pkgs,
  ...
}:

let
  cfg = config.programs.kde-screen-corners;
in
{
  options.programs.kde-screen-corners = {
    enable = lib.mkEnableOption "rounded screen corners for KDE Plasma (KWin desktop effect)";

    package = lib.mkOption {
      type = lib.types.package;
      default = pkgs.callPackage ./package.nix { };
      defaultText = lib.literalMD "the package built from this flake";
      description = "The kde-screen-corners package to use.";
    };

    enabledByDefault = lib.mkOption {
      type = lib.types.bool;
      default = true;
      description = ''
        Turn the effect on for every user. Each user can still turn it off in
        System Settings > Window Management > Desktop Effects.
      '';
    };

    radius = lib.mkOption {
      type = lib.types.ints.between 1 60;
      default = 10;
      description = "Default corner radius in pixels (each user can change it).";
    };

    color = lib.mkOption {
      type = lib.types.enum [
        "black"
        "very-dark-gray"
        "dark-gray"
        "white"
      ];
      default = "black";
      description = "Default mask color (each user can change it).";
    };

    screens = lib.mkOption {
      type = lib.types.listOf (lib.types.ints.between 1 4);
      default = [ ];
      example = [ 1 ];
      description = ''
        Screens to round by default, by number: 1 is the primary screen, the
        others follow the order set in Display Configuration. Empty means all
        screens (screens beyond the fourth are always rounded).
      '';
    };
  };

  config = lib.mkIf cfg.enable {
    environment.systemPackages = [ cfg.package ];

    # System-wide defaults: KDE reads /etc/xdg/kwinrc before ~/.config/kwinrc,
    # so the user's own settings still win.
    environment.etc."xdg/kwinrc".text = lib.generators.toINI { } {
      Plugins = {
        kdescreencornersEnabled = cfg.enabledByDefault;
      };
      Effect-kdescreencorners = {
        Radius = cfg.radius;
        Color =
          {
            black = "Black";
            very-dark-gray = "VeryDarkGray";
            dark-gray = "DarkGray";
            white = "White";
          }
          .${cfg.color};
      }
      // lib.genAttrs [ "Screen1" "Screen2" "Screen3" "Screen4" ] (
        name: cfg.screens == [ ] || lib.elem (lib.toInt (lib.removePrefix "Screen" name)) cfg.screens
      );
    };
  };
}
