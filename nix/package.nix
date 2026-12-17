{
  lib,
  stdenvNoCC,
  python3,
  gtk3,
  gtk-layer-shell,
  gobject-introspection,
  wrapGAppsHook3,
  qt6,
}:

let
  pythonEnv = python3.withPackages (ps: [
    ps.pygobject3
    ps.pycairo
    ps.pyqt6
  ]);
in
stdenvNoCC.mkDerivation {
  pname = "kde-screen-corners";
  version = "1.1.1";

  src = lib.fileset.toSource {
    root = ../.;
    fileset = lib.fileset.unions [
      ../kde-screen-corners.py
      ../kde-screen-corners-settings.py
      ../kde-screen-corners-settings.desktop
      ../kde-screen-corners.conf.example
    ];
  };

  nativeBuildInputs = [
    wrapGAppsHook3
    gobject-introspection
    qt6.wrapQtAppsHook
  ];

  buildInputs = [
    gtk3
    gtk-layer-shell
    pythonEnv
    qt6.qtbase
    qt6.qtwayland
  ];

  # one wrapper for both GTK (corners) and Qt (settings window)
  dontWrapGApps = true;
  preFixup = ''
    qtWrapperArgs+=("''${gappsWrapperArgs[@]}")
  '';

  installPhase = ''
    runHook preInstall
    install -Dm755 kde-screen-corners.py $out/bin/kde-screen-corners
    install -Dm755 kde-screen-corners-settings.py $out/bin/kde-screen-corners-settings
    install -Dm644 kde-screen-corners-settings.desktop \
      $out/share/applications/kde-screen-corners-settings.desktop
    substituteInPlace $out/share/applications/kde-screen-corners-settings.desktop \
      --replace-fail "Exec=kde-screen-corners-settings" "Exec=$out/bin/kde-screen-corners-settings"
    install -Dm644 kde-screen-corners.conf.example \
      $out/share/doc/kde-screen-corners/kde-screen-corners.conf.example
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
