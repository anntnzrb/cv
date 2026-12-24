{
  formatter,
  lib,
  runCommand,
}:
runCommand "formatting"
  {
    src = lib.fileset.toSource {
      root = ../../.;
      fileset = lib.fileset.difference ../../. ../../certs;
    };
    nativeBuildInputs = [ formatter ];
  }
  ''
    cp -r $src source
    chmod -R u+w source
    cd source
    # Outside a Git worktree, treefmt defaults to the directory of its config file,
    # which is /nix/store. Always pass the root.
    treefmt --ci --walk filesystem --tree-root "$PWD"
    touch $out
  ''
