{
  lib,
  stdenvNoCC,
}:

stdenvNoCC.mkDerivation {
  pname = "kde-screen-corners";
  version = "2.0.1";

  src = ../package;

  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/kwin/effects/kdescreencorners
    cp -r metadata.json contents $out/share/kwin/effects/kdescreencorners/
    runHook postInstall
  '';

  meta = {
    description = "Rounded screen corners for KDE Plasma (KWin desktop effect)";
    homepage = "https://github.com/SeeDborg/kde-screen-corners";
    license = lib.licenses.gpl3Plus;
    platforms = lib.platforms.linux;
  };
}
