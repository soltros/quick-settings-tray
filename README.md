# Quick Settings Tray

A GNOME Shell extension that puts AppIndicator and KStatusNotifierItem icons in
their own section of the Quick Settings menu, opened from the top-right corner.

Requires GNOME Shell 50 or 51.

![Screenshot of the Quick Settings Tray](quick-settings-tray.png)

## Using it

Icons appear in a six-column grid. The section scrolls when it fills up. Passive
icons are hidden, and icons requesting attention are highlighted.

- Click or right-click an icon to open its application menu.
- Use the keyboard to focus an icon and open its menu.
- Middle-click sends the application's secondary action.
- Scroll over an icon to send scroll events to the application.
- For applications without a DBusMenu, clicking sends an activation request.

Disable other AppIndicator or StatusNotifierItem extensions first. Only one
extension can own the tray service. If another one is running, Quick Settings
Tray shows a message and waits for it to stop.

Legacy XEmbed icons and applications that only provide a native `ContextMenu`
are not supported.

## Install from source

Build the ZIP from this directory:

```sh
python3 scripts/pack.py
gnome-extensions install --force dist/quick-settings-tray@soltros.zip
```

Log out and back in so GNOME discovers the extension, then enable it:

```sh
gnome-extensions enable quick-settings-tray@soltros
```

Open Quick Settings to find the **System Tray** section. After installing an
update, log out and back in to load the new code.

## NixOS

The package is also available through
[soltros_nixpkgs](https://github.com/soltros/soltros_nixpkgs). With its overlay enabled:

```nix
environment.systemPackages = [ pkgs.quick-settings-tray ];
```

Rebuild, log out and back in, and enable the extension with the command above.
The Nix package has its own release history; this repository contains the
standalone extension source.

## Packaging and checks

The pack script includes only runtime files and the license. `metadata.json`
is at the ZIP root. Compiled schemas, tests, and build scripts are excluded.
GNOME compiles the schema during installation.

```sh
python3 scripts/pack.py
shexli dist/quick-settings-tray@soltros.zip
```

The submission archive was checked with shexli 0.2.1 and tree-sitter 0.25.2.
Tree-sitter 0.26.0 crashed during validation in our test environment.

The test fixture in `tests/fixture.js` exports fourteen synthetic tray items,
using both bus-name and object-path registration. It includes an item without
a DBusMenu. Run it with GJS on an isolated GNOME session's bus, then run
`python3 tests/check-session.py BUS_ADDRESS`. The test session needs Shell Eval
access; do not enable unsafe mode on your normal desktop for this.

The checks cover registration, grid wrapping, passive and attention states,
menu updates, action delivery, activation, repeated disable/enable, and cleanup
when applications exit.

## Credits and license

The AppIndicator and DBusMenu backend comes from
[Ubuntu's AppIndicator extension](https://github.com/ubuntu/gnome-shell-extension-appindicator),
revision `df4b5f790d54e649dc3a141874e00f26710dce6a`.

This version replaces the panel UI with a Quick Settings section, permits items
without DBusMenu, performs application discovery through cancellable D-Bus
calls, and fixes menu reordering for GNOME 50. Upstream copyright notices are
kept in the source files.

Licensed under GPL-2.0-or-later. See [LICENSE](LICENSE).
