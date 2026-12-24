{ flake, ... }:
{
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
      ];
      runtimeEnv = flake.lib.typstEnv pkgs;
      extraShellCheckFlags = [ "--enable=all" ];
      excludeShellChecks = [
        "SC2250"
        "SC2310"
      ];
      text = builtins.readFile (flake + "/bin/cv");
    };
}
