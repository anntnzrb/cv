{ pkgs, flake, ... }:
pkgs.runCommand "formatting"
  {
    nativeBuildInputs = [ flake.formatter.${pkgs.stdenv.hostPlatform.system} ];
  }
  ''
    cp -r ${flake} source
    chmod -R u+w source
    cd source
    # Outside a Git worktree, treefmt defaults to the directory of its config file,
    # which is /nix/store. Always pass the root.
    treefmt --ci --walk filesystem --tree-root "$PWD"
    touch $out
  ''
