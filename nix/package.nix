{
  lib,
  stdenvNoCC,
  python3,
  gtk3,
  gtk-layer-shell,
  gobject-introspection,
  wrapGAppsHook3,
}:

stdenvNoCC.mkDerivation {
  pname = "kde-screen-corners";
  version = "1.0.0";

  src = ../kde-screen-corners.py;
  dontUnpack = true;

  nativeBuildInputs = [
    wrapGAppsHook3
    gobject-introspection
  ];

  buildInputs = [
    gtk3
    gtk-layer-shell
    (python3.withPackages (ps: [
      ps.pygobject3
      ps.pycairo
    ]))
  ];

  installPhase = ''
    runHook preInstall
    install -Dm755 $src $out/bin/kde-screen-corners
    install -Dm644 ${../kde-screen-corners.desktop} \
      $out/share/applications/kde-screen-corners.desktop
    runHook postInstall
  '';

  meta = {
    description = "Rounded screen corners for KDE Plasma on Wayland";
    homepage = "https://github.com/SeeDborg/kde-screen-corners";
    license = lib.licenses.gpl3Plus;
    platforms = lib.platforms.linux;
    mainProgram = "kde-screen-corners";
  };
}
