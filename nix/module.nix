{
  config,
  lib,
  pkgs,
  ...
}:

let
  cfg = config.programs.kde-screen-corners;

  launcher = pkgs.writeShellScript "kde-screen-corners-launcher" ''
    ${lib.optionalString (cfg.users != [ ]) ''
      case " ${lib.concatStringsSep " " cfg.users} " in
        *" $(${pkgs.coreutils}/bin/id -un) "*) ;;
        *) exit 0 ;;
      esac
    ''}
    exec ${lib.getExe cfg.package}
  '';
in
{
  options.programs.kde-screen-corners = {
    enable = lib.mkEnableOption "rounded screen corners for KDE Plasma (Wayland)";

    package = lib.mkOption {
      type = lib.types.package;
      default = pkgs.callPackage ./package.nix { };
      defaultText = lib.literalMD "the package built from this flake";
      description = "The kde-screen-corners package to use.";
    };

    radius = lib.mkOption {
      type = lib.types.ints.positive;
      default = 10;
      description = ''
        Default corner radius in pixels. These settings are system-wide
        defaults (written to /etc/xdg/kde-screen-corners.conf): each user can
        still change them in the settings window.
      '';
    };

    color = lib.mkOption {
      type = lib.types.str;
      default = "black";
      example = "#202020";
      description = "Mask color (any CSS color understood by GTK).";
    };

    monitors = lib.mkOption {
      type = lib.types.listOf lib.types.str;
      default = [ ];
      example = [ "Dell" ];
      description = ''
        Monitors to round, matched against their manufacturer/model
        (run `kde-screen-corners --list-monitors`). Empty means all monitors.
      '';
    };

    users = lib.mkOption {
      type = lib.types.listOf lib.types.str;
      default = [ ];
      example = [ "alice" ];
      description = "Only start for these user accounts. Empty means every user.";
    };

    autoExclude = lib.mkOption {
      type = lib.types.bool;
      default = true;
      description = ''
        If the KDE Rounded Corners KWin effect is installed, add the corner
        masks to its exclusion list automatically.
      '';
    };
  };

  config = lib.mkIf cfg.enable {
    environment.systemPackages = [ cfg.package ];

    # system-wide defaults; ~/.config/kde-screen-corners.conf (settings window) overrides them
    environment.etc."xdg/kde-screen-corners.conf".text = lib.generators.toINI { } {
      General = {
        radius = cfg.radius;
        color = cfg.color;
        monitors = lib.concatStringsSep ", " cfg.monitors;
        auto_exclude = cfg.autoExclude;
      };
    };

    environment.etc."xdg/autostart/kde-screen-corners.desktop".text = ''
      [Desktop Entry]
      Type=Application
      Name=KDE Screen Corners
      Comment=Rounded screen corners
      Exec=${launcher}
      Icon=preferences-desktop-display
      NoDisplay=true
      OnlyShowIn=KDE;
    '';
  };
}
