{
  mkShellNoCC,
  runCommand,
  shfmt,
  source-sans,
  typst,
  typstyle,
}:
mkShellNoCC {
  packages = [
    shfmt
    typst
    typstyle
  ];
  env = import ./typst-env.nix { inherit runCommand source-sans; };
}
