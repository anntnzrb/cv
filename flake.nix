{
  description = "Bilingual CV built with Typst";

  inputs.nixpkgs.url = "https://channels.nixos.org/nixos-unstable/nixexprs.tar.xz";

  outputs =
    { self, nixpkgs }:
    let
      forAllSystems =
        f:
        nixpkgs.lib.genAttrs [
          "aarch64-darwin"
          "x86_64-linux"
        ] (system: f nixpkgs.legacyPackages.${system} system);
    in
    {
      packages = forAllSystems (
        pkgs: system: {
          default = pkgs.callPackage ./nix/package.nix { };
          pdfs = pkgs.callPackage ./nix/pdfs.nix { cv = self.packages.${system}.default; };
        }
      );

      devShells = forAllSystems (
        pkgs: _: {
          default = pkgs.callPackage ./nix/devshell.nix { };
        }
      );

      formatter = forAllSystems (pkgs: _: pkgs.callPackage ./nix/formatter.nix { });

      checks = forAllSystems (
        pkgs: system: {
          inherit (self.packages.${system}) pdfs;
          formatting = pkgs.callPackage ./nix/checks/formatting.nix {
            formatter = self.formatter.${system};
          };
        }
      );
    };
}
