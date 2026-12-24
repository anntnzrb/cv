{
  runCommand,
  source-sans,
  typst,
  writeShellApplication,
}:
writeShellApplication {
  name = "cv";
  runtimeInputs = [ typst ];
  runtimeEnv = import ./typst-env.nix { inherit runCommand source-sans; };
  extraShellCheckFlags = [ "--enable=all" ];
  excludeShellChecks = [
    "SC2250"
    "SC2310"
  ];
  text = builtins.readFile ../bin/cv;
}
