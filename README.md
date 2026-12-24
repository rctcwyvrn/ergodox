# ergodox

QMK firmware for an ErgoDox EZ Shine. Keymaps live in `keymaps/<name>/keymap.c`.

- `lily-qwerty-code`: the default. Its `readme.md` describes every layer.

```sh
nix build                          # default keymap, result/*.hex
nix build .#<name>                 # a specific one
nix run .#flash                    # build and flash the default
nix run .#flash-<name>             # build and flash a specific one
nix develop                        # shell with qmk and teensy-loader-cli
```

`python3 visualize.py [name]` redraws `keymap.html` from `keymap.c`.

Flashing without root needs `hardware.keyboard.qmk.enable = true;` in the NixOS config.

A new folder in `keymaps/` becomes a build target. To change the default, edit
`defaultKeymap` in `flake.nix`.

`reference/` holds the `.hex` built in 2022. Since then the top row became
`1234567890-=`, replacing the symbols and the `{ }` keys, Alt and Super swapped
places, brightness keys replaced the mouse wheel, and Fn + Backspace became Reset.
To flash it, run this in `nix develop`:

```sh
teensy-loader-cli -mmcu=atmega32u4 -w -v reference/lily-qwerty-code.hex
```

QMK is pinned to b2ad047d, the commit it was built from.
