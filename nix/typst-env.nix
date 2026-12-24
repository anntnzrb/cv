{ runCommand, source-sans }:
{
  TYPST_FONT_PATHS = runCommand "cv-fonts" { } ''
    mkdir $out
    cp ${source-sans}/share/fonts/opentype/SourceSans3-{Regular,It,Bold,BoldIt}.otf $out
  '';
  TYPST_IGNORE_SYSTEM_FONTS = "true";
}
