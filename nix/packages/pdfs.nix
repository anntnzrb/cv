{ pkgs, flake, ... }:
let
  manifest = fromTOML (builtins.readFile (flake + "/typst.toml"));
in
pkgs.stdenvNoCC.mkDerivation {
  pname = manifest.package.name;
  inherit (manifest.package) version;
  src = flake;
  nativeBuildInputs = [ (flake.lib.mkCvScript pkgs) ];

  buildPhase = ''
    runHook preBuild
    cv build
    runHook postBuild
  '';

  doCheck = true;
  checkPhase = ''
    runHook preCheck
    cv validate
    runHook postCheck
  '';

  installPhase = ''
    runHook preInstall
    mkdir -p $out
    cp out/*.pdf $out/
    runHook postInstall
  '';
}
