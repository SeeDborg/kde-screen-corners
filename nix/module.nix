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
    enable = lib.mkEnableOption "rounded screen corners for KDE Plasma (KWin script)";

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
        Turn the script on for every user. Each user can still turn it off in
        System Settings > Window Management > KWin Scripts.
      '';
    };

    radius = lib.mkOption {
      type = lib.types.ints.between 1 60;
      default = 10;
      description = "Default corner radius in pixels (each user can change it).";
    };

    color = lib.mkOption {
      type = lib.types.str;
      default = "black";
      example = "#202020";
      description = "Default mask color (each user can change it).";
    };

    monitors = lib.mkOption {
      type = lib.types.listOf lib.types.str;
      default = [ ];
      example = [ "DP-1" ];
      description = ''
        Screens to round by default, matched against their connector name,
        manufacturer or model. Empty means all screens.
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
      Script-kdescreencorners = {
        Radius = cfg.radius;
        Color = cfg.color;
        Monitors = lib.concatStringsSep ", " cfg.monitors;
      };
    };
  };
}
