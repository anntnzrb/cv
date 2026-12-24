{
  cv,
  lib,
  runCommand,
}:
runCommand "cv-pdfs"
  {
    src = lib.fileset.toSource {
      root = ../.;
      fileset = lib.fileset.unions [
        ../assets
        ../certs
        ../src
        ../templates
      ];
    };
    nativeBuildInputs = [ cv ];
  }
  ''
    cp -r $src/* .
    cv validate
    cv build
    mv out $out
  ''
