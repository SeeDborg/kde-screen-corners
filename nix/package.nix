{
  lib,
  stdenvNoCC,
}:

stdenvNoCC.mkDerivation {
  pname = "kde-screen-corners";
  version = "2.0.0";

  src = ../package;

  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p $out/share/kwin/scripts/kdescreencorners
    cp -r metadata.json contents $out/share/kwin/scripts/kdescreencorners/
    runHook postInstall
  '';

  meta = {
    description = "Rounded screen corners for KDE Plasma (KWin script)";
    homepage = "https://github.com/SeeDborg/kde-screen-corners";
    license = lib.licenses.gpl3Plus;
    platforms = lib.platforms.linux;
  };
}
