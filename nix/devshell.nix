{
  mkShellNoCC,
  runCommand,
  source-sans,
  typstyle,
}:
mkShellNoCC {
  packages = [
    typst
  ];
  env = import ./typst-env.nix { inherit runCommand source-sans; };
}
