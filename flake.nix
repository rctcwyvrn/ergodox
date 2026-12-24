{
  description = "ErgoDox EZ Shine firmware (QMK)";

  inputs = {
    # Same revision as ~/code/nixos, so the toolchain is shared.
    nixpkgs.url = "github:NixOS/nixpkgs/619c39f6eac5d1ed6b8f073a9414baf7034b2356";

    # The commit the 2022 firmware was built from, plus the two submodules AVR needs.
    qmk_firmware = {
      url = "github:qmk/qmk_firmware/b2ad047d7f09be14667927d058b36737d8248994";
      flake = false;
    };
    lufa = {
      url = "github:qmk/lufa/549b97320d515bfca2f95c145a67bd13be968faa";
      flake = false;
    };
    printf = {
      url = "github:qmk/printf/c2e3b4e10d281e7f0f694d3ecbd9f320977288cc";
      flake = false;
    };
  };

  outputs =
    {
      self,
      nixpkgs,
      qmk_firmware,
      lufa,
      printf,
    }:
    let
      system = "x86_64-linux";
      pkgs = nixpkgs.legacyPackages.${system};
      inherit (pkgs) lib;

      # This QMK revision still imports Python modules the current CLI package dropped.
      qmk = pkgs.qmk.overridePythonAttrs (old: {
        dependencies = (old.dependencies or old.propagatedBuildInputs) ++ (with pkgs.python3Packages; [
          appdirs
          colorama
          pillow
          pyserial
        ]);
      });

      defaultKeymap = "lily-qwerty-code";
      keymaps = lib.attrNames (lib.filterAttrs (_: t: t == "directory") (builtins.readDir ./keymaps));

      firmware =
        keymap:
        pkgs.stdenvNoCC.mkDerivation {
          name = "ergodox-${keymap}";
          src = qmk_firmware;
          nativeBuildInputs = [ qmk ];
          postPatch = ''
            rm -rf lib/lufa lib/printf
            cp -r ${lufa} lib/lufa
            cp -r ${printf} lib/printf
            cp -r ${./keymaps}/${keymap} keyboards/ergodox_ez/keymaps/
            chmod -R u+w .
            patchShebangs util
            # ast.Num was removed in Python 3.14
            substituteInPlace lib/python/qmk/math.py \
              --replace-fail "ast.Num" "ast.Constant" --replace-fail "node.n" "node.value"
          '';
          buildPhase = ''
            runHook preBuild
            export HOME=$TMPDIR
            make ergodox_ez/shine:${keymap} SKIP_GIT=yes SKIP_VERSION=yes ALLOW_WARNINGS=yes COLOR=false -j$NIX_BUILD_CORES
            runHook postBuild
          '';
          installPhase = ''
            install -Dm644 .build/ergodox_ez_shine_${keymap}.hex $out/${keymap}.hex
            install -Dm644 .build/ergodox_ez_shine_${keymap}.elf $out/${keymap}.elf
          '';
          dontFixup = true;
        };

      flash =
        keymap:
        pkgs.writeShellApplication {
          name = "flash-${keymap}";
          runtimeInputs = [ pkgs.teensy-loader-cli ];
          text = ''
            echo "Flashing ${keymap}. Press Fn + Backspace, or the reset button (small hole, top right of the right half)."
            teensy-loader-cli -mmcu=atmega32u4 -w -v ${firmware keymap}/${keymap}.hex
          '';
        };
    in
    {
      # nix build            default keymap
      # nix build .#<name>   any folder in keymaps/
      packages.${system} = lib.genAttrs keymaps firmware // {
        default = firmware defaultKeymap;
      };

      # nix run .#flash          default keymap
      # nix run .#flash-<name>   any folder in keymaps/
      apps.${system} =
        let
          app = k: {
            type = "app";
            program = lib.getExe (flash k);
          };
        in
        lib.listToAttrs (map (k: lib.nameValuePair "flash-${k}" (app k)) keymaps)
        // {
          flash = app defaultKeymap;
        };

      devShells.${system}.default = pkgs.mkShellNoCC {
        packages = [
          qmk
          pkgs.teensy-loader-cli
        ];
      };
    };
}
