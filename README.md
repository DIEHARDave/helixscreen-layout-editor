# HelixScreen Layout Editor

A single static web page for arranging [HelixScreen](https://github.com/prestonbrown/helixscreen)'s home-screen widgets on your computer, then copying the result to the printer. It also [installs HelixScreen plugins](#install-plugins) from GitHub releases.

Nothing is installed on the printer. The page talks to Moonraker over HTTP:

- On a standard HelixScreen install, **Apply on printer** does everything through Moonraker. It backs up `settings.json`, stops HelixScreen, writes the new layout and starts HelixScreen again.
- On other installs, you copy the edited `settings.json` over SSH. The page shows the commands.

Tested with HelixScreen 1.2.0-alpha.1 on a FLSUN T1 Pro (480x272): read, edit, export, copy and restart.

## Use

1. Put `index.html` on any static web server on your network, or open it from disk. Optionally add a `printers.json` next to it (see below).
2. **Find printers…** scans the subnet for Moonraker and reads each printer's HelixScreen setup. That covers the model, screen size, where `settings.json` lives, and whether Moonraker can stop and start HelixScreen. Add the ones you want. **Detect** in Printers… refreshes a single printer.
3. **Read from printer** loads the layout the printer's HelixScreen publishes to Moonraker (`helix-screen` / `home_layout` in the database). HelixScreen publishes it once the layout has been edited on the printer. If Moonraker can see `settings.json` (set "Config path" under Printers…), the whole file is loaded instead.
4. **Open settings.json…** loads the printer's real config file, for printers where Moonraker can't see it. Exporting needs it, because the page writes the whole file back with only the home layout changed. If you already started editing a layout read from Moonraker, you can keep those edits and just attach the file.
5. Edit the Home screen (HelixScreen's other screens have fixed layouts): drag tiles, drag the corner to resize, add widgets from the list, add pages, set the main page. Tiles show HelixScreen's own icons and turn red when HelixScreen would move or shrink them.
6. **Apply on printer** is available when Moonraker can see `settings.json` and HelixScreen is in its service list. It re-reads the file after stopping HelixScreen, so other settings changed in the meantime are kept, and it confirms the result from the layout HelixScreen publishes after starting.
7. Otherwise, **Export settings.json** downloads the file. **SSH instructions** (top right) shows the ssh commands for the selected printer, in this order:
   1. Stop HelixScreen and back up the old file.
   2. Copy the new file.
   3. Start HelixScreen.

**HelixScreen must be stopped before a new file is copied in** (Apply on printer does this for you). It reads `settings.json` only at startup and writes the whole file back whenever it saves anything. A file copied in while it runs gets overwritten.

The commands use `cat` over ssh rather than scp, so they also work on printers without an sftp server. They are written for a POSIX shell (Git Bash, macOS, Linux).

## Install plugins

The **Plugins** button at the top switches to the plugin installer: HelixScreen plugins from [Helix Plugins Manager's catalog](https://github.com/DIEHARDave/helix-plugin-manager/blob/main/catalog.json), installed on the selected printer without SSH.

1. Pick the printer and press **Read plugins**. The list shows each plugin, the version on the printer and the latest GitHub release.
2. **Install** (or **Update to vX**) downloads the plugin's folder from that release in the browser, shows its size and the permissions its `manifest.json` asks for, and writes it into `config/helixscreen/plugins/<id>` through Moonraker. Every file is downloaded before the first write, `manifest.json` is written last, and files the new version no longer has are deleted. A plugin over HelixScreen's sync limits (128 files, 8 MB, 4 MB a file) is refused.
3. On the printer's screen, open **Settings > Plugins**, turn the plugin on and allow what it asks for. HelixScreen never turns a new plugin on by itself.

Start with **Helix Plugins Manager**. Once it is on, its Get Plugins tab installs and updates the rest from the screen, printer plugins included.

- Printer plugins (Klipper/Moonraker side, such as LaneTag for Klipper) are listed but not installed from here: they need the printer's own plugin system. Install them from the manager's Get Plugins tab.
- A plugin that already updates another way is left alone: a git clone with a Moonraker update manager entry, or a Snapmaker U1 update script. The row says where it updates.
- A plugin installed from this page is recorded like one installed from the manager's Get Plugins tab (Moonraker database `helix_plugin_manager` / `installed`), so **Remove** is offered in both places.
- The page asks GitHub's API for each latest release, without a login. GitHub allows 60 such requests an hour per network.
- The page must be served over plain `http://` (or opened from disk): a browser blocks an `https://` page from talking to a printer's `http://` Moonraker.

## Printers

The printer list is kept in the browser (localStorage) and edited under **Printers…**. On first load, the page takes its list from a `printers.json` next to `index.html` if there is one. Otherwise it uses built-in templates. See [printers.example.json](printers.example.json). `printers.json` is in `.gitignore`.

| Field | Meaning |
| --- | --- |
| `url` | Moonraker, e.g. `http://192.168.1.50:7125` |
| `screen` | Panel resolution: `480x272`, `480x320`, `800x480`, `1024x600`, `1280x720`, `1920x1080`, `320x240`, `480x800`, `272x480` |
| `platform` | Which stop/start commands to show: `flsun_t1`, `snapmaker_u1`, `generic_init` |
| `ssh` | `user@host` for the commands |
| `path` | Absolute path of HelixScreen's `settings.json` on the printer |
| `cfgPath` | `settings.json` relative to Moonraker's `config` root, if Moonraker can see it (empty otherwise) |

Known printers:

| Printer | Screen | Grid | settings.json |
| --- | --- | --- | --- |
| FLSUN T1 Pro | 480x272 | 12x8 | `/home/pi/helixscreen/config/settings.json` |
| Snapmaker U1 | 480x320 | 10x8 | `/home/lava/printer_data/config/helixscreen/settings.json` |

Each printer's Moonraker must allow the page's origin in `[authorization] cors_domains` in moonraker.conf.

## Layout rules

These come from the HelixScreen source:

- Positions and sizes count **tracks**, which are half a cell. The grid string, e.g. `12x8`, is in tracks.
- The grid for each screen size is HelixScreen's measured home content box (`tests/test_helpers/measured_grids.h`).
- Widget sizes, snap steps and hardware requirements come from `src/system/panel_widget_registry.cpp`. They are copied into `CATALOG_ROWS` in `index.html`, so update that table when HelixScreen adds or changes widgets.
- The home node is written the way HelixScreen's `write_to` does it. Unknown keys are kept. `anchors`, `default`, `layout_units`, `legacy_rows`, `grid` and `parked_grids` are replaced.
- On page 1, HelixScreen re-adds any default-on widget that is missing. The export therefore writes removed ones as `enabled: false`.
- Changing the screen size converts the layout by scaling cell boundaries. This is simpler than HelixScreen's own port, so check the result.
- Hardware hints (e.g. no bed mesh, no chamber) come from Klipper's object list and are only hints. HelixScreen still places those widgets, dimmed.

## License

GPL-3.0, like HelixScreen.
