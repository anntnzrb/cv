{
  lib,
  nixfmt-tree,
  shfmt,
  typstyle,
}:
nixfmt-tree.override {
  settings.formatter = {
    typstyle = {
      command = lib.getExe typstyle;
      options = [ "-i" ];
      includes = [ "*.typ" ];
    };
    shfmt = {
      command = lib.getExe shfmt;
      options = [
        "-i=4"
        "-s"
        "-w"
      ];
      includes = [ "bin/*" ];
    };
  };
}
