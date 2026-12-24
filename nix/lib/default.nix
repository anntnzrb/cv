{ flake, ... }:
{
  # Fonts come from Nix alone, so every machine renders the same PDF.
  typstEnv = pkgs: {
    TYPST_FONT_PATHS = "${pkgs.source-sans}/share/fonts";
    TYPST_IGNORE_SYSTEM_FONTS = "true";
  };

  mkCvScript =
    pkgs:
    pkgs.writeShellApplication {
      name = "cv";
      runtimeInputs = with pkgs; [
        typst
        yq-go
        findutils
      ];
      runtimeEnv = flake.lib.typstEnv pkgs;
      text = builtins.readFile (flake + "/bin/cv");
    };
}
