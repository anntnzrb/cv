{ pkgs, flake, ... }:
pkgs.mkShell {
  packages = with pkgs; [
    typst
    typstyle
    shfmt
    yq-go
  ];
  env = flake.lib.typstEnv pkgs;
}
