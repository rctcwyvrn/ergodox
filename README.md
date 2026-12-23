# ergodox

QMK firmware for an ErgoDox EZ Shine. Keymaps live in `keymaps/<name>/keymap.c`.

- `lily-qwerty-code`: the default
- `lily-qwerty-code-staggered-pinky`: an experiment with the pinky columns moved down a row

```sh
nix build                          # default keymap, result/*.hex
nix build .#<name>                 # a specific one
nix run .#flash                    # build and flash the default
nix run .#flash-<name>             # build and flash a specific one
nix develop                        # shell with qmk and teensy-loader-cli
```

`python3 visualize.py [name]` redraws `keymap.html` from `keymap.c`. The ASCII diagrams in
the keymap folders show the upstream layout, not the current keys.

Flashing without root needs `hardware.keyboard.qmk.enable = true;` in the NixOS config.

A new folder in `keymaps/` becomes a build target. To change the default, edit
`defaultKeymap` in `flake.nix`.

`reference/` holds the `.hex` files built in 2022. Both keymaps produce the same key
tables as those builds.

QMK is pinned to b2ad047d, the commit those were built from.
