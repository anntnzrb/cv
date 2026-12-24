{
  description = "Bilingual CV built with Typst";

  inputs.nixpkgs.url = "https://channels.nixos.org/nixos-unstable/nixexprs.tar.xz";

  outputs =
    { self, nixpkgs }:
    let
      inherit (nixpkgs) lib;
      inherit (lib) fileset;

      forAllSystems =
        f:
        lib.genAttrs [
          "aarch64-darwin"
          "aarch64-linux"
          "x86_64-linux"
        ] (system: f nixpkgs.legacyPackages.${system} self.packages.${system});

      typstEnv = pkgs: {
        TYPST_FONT_PATHS = pkgs.runCommand "cv-fonts" { } ''
          mkdir $out
          cp ${pkgs.source-sans}/share/fonts/opentype/SourceSans3-{Regular,It,Bold,BoldIt}.otf $out
        '';
        TYPST_IGNORE_SYSTEM_FONTS = "true";
      };
    in
    {
      packages = forAllSystems (
        pkgs: packages: {
          default = pkgs.writeShellApplication {
            name = "cv";
            runtimeInputs = [ pkgs.typst ];
            runtimeEnv = typstEnv pkgs;
            extraShellCheckFlags = [ "--enable=all" ];
            excludeShellChecks = [
              "SC2250"
              "SC2310"
            ];
            text = builtins.readFile ./bin/cv;
          };

          pdfs =
            pkgs.runCommand "cv-pdfs"
              {
                src = fileset.toSource {
                  root = ./.;
                  fileset = fileset.unions [
                    ./assets
                    ./certs
                    ./src
                    ./templates
                  ];
                };
                nativeBuildInputs = [ packages.default ];
              }
              ''
                cp -r $src/* .
                cv validate
                cv build
                mv out $out
              '';
        }
      );

      formatter = forAllSystems (
        pkgs: _:
        pkgs.nixfmt-tree.override {
          settings.formatter = {
            typstyle = {
              command = lib.getExe pkgs.typstyle;
              options = [ "-i" ];
              includes = [ "*.typ" ];
            };
            shfmt = {
              command = lib.getExe pkgs.shfmt;
              options = [
                "-s"
                "-w"
              ];
              includes = [ "bin/*" ];
            };
          };
        }
      );

      devShells = forAllSystems (
        pkgs: _: {
          default = pkgs.mkShellNoCC {
            packages = [ pkgs.typst ];
            env = typstEnv pkgs;
          };
        }
      );

      checks = forAllSystems (
        pkgs: packages: {
          inherit (packages) pdfs;

          formatting =
            pkgs.runCommand "formatting"
              {
                src = fileset.toSource {
                  root = ./.;
                  fileset = fileset.difference ./. ./certs;
                };
                nativeBuildInputs = [ self.formatter.${pkgs.stdenv.hostPlatform.system} ];
              }
              ''
                cp -r $src source
                chmod -R u+w source
                cd source
                # Outside a Git worktree, treefmt defaults to the directory of its config file,
                # which is /nix/store. Always pass the root.
                treefmt --ci --walk filesystem --tree-root "$PWD"
                touch $out
              '';
        }
      );
    };
}
