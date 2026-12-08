<p align="center"><img src="assets/flat/wonda-flat-256.png" width="120" alt="WondaOS logo"></p>

<h1 align="center">WondaOS Everest</h1>
<p align="center">A free, open-source desktop OS with a beautifully familiar, modern look.<br>Light, fast, no ads, no telemetry.</p>

<p align="center">
  <a href="https://hark.com/site/d818d2af-632e-483d-a74f-b05ed13997b9?hark_region=eu"><b>Official website</b></a> ·
  <a href="https://youtu.be/o4iJ-VxjGRE"><b>Watch the trailer</b></a>
</p>

![WondaOS Everest desktop](docs/screenshots/everest-desktop-light.png)

## Highlights
- Centred taskbar and a glass Start menu
- Its own search flyout for apps, files, settings and the web
- Quick Settings for Wi-Fi, Bluetooth, night light and volume
- Light and dark modes, plus original wallpapers
- Full-screen WondaOS Setup and a friendly first-run welcome
- Runs Windows `.exe` apps with Wine
- Boots on just 512 MB of RAM
- Free and open source, with no ads and no telemetry

## Status
WondaOS Everest is in **beta**. A test ISO for x64 is out now; the full release for **x64, ARM64 and RISC-V64** is coming soon. Downloads are on the [official website](https://hark.com/site/d818d2af-632e-483d-a74f-b05ed13997b9?hark_region=eu).

## Screenshots
| | |
|---|---|
| ![Start](docs/screenshots/everest-start-mica.png) | ![Search](docs/screenshots/everest-search-flyout-dark.png) |
| ![Quick Settings](docs/screenshots/everest-quicksettings-light.png) | ![File Explorer](docs/screenshots/everest-files-light.png) |
| ![Setup](docs/screenshots/v6-setup-location.png) | ![Dark mode](docs/screenshots/everest-desktop-dark.png) |

## Building
WondaOS is built from Debian (trixie) with the scripts in [`scripts/`](scripts):

1. `00-host.sh` – host tools and debootstrap
2. `01-packages.sh`, `01b-wine.sh` – packages and Wine
3. `02-assets.sh`, `03-*.sh` – branding, desktop and system customisation (applies [`overlay/`](overlay))
4. `04-iso.sh` – builds the hybrid BIOS/UEFI live ISO

`runall.sh` runs the whole pipeline. You need root, debootstrap, squashfs-tools, xorriso and mtools; building on non-x86 hosts uses qemu-user-static.

## Credits
WondaOS stands on Debian, Xfce, Calamares, Wine, Chromium and the Fluent and Papirus icon and GTK themes (see `assets/FLUENT-SOURCE.txt`). The Selawik font is under the SIL Open Font License (`assets/fonts/selawik/LICENSE.txt`). WondaOS is an independent project and is not affiliated with Microsoft.

## License
WondaOS's own code is released under the [GNU GPL v3](LICENSE). Bundled third-party components keep their own licenses.
