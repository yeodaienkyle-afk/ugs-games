# Sans DDLC Revived 1.0.1

A Doki Doki Literature Club Ren'Py 7 mod release for Windows, macOS and Linux.

- source zip: https://drive.google.com/file/d/15QijAGzlY_RSnA9Q4WYCAcMTIo4Ek39F/view

`SANS_DDLC_REVIVED-1.0.1-Renpy7Mod/` is the complete PC release copied out of the official zip. Download the
folder, unpack it, and run the launcher inside (`SANS_DDLC_REVIVED.exe`, the `.app`, or `LinuxLauncher.sh`).

Two archives were larger than a comfortable single file, so they are stored as parts in the same directory:

- `scripts.rpa` (243 MB) → `scripts.rpa`, `scripts2.rpa` … `scripts7.rpa` (7 parts, 19–42 MB each)
- `mod_assets.rpa` (108 MB) → `mod_assets.rpa`, `mod_assets2.rpa`, `mod_assets3.rpa` (3 parts, 29–40 MB each)

Every part is a complete RPA-3.0 archive with its own index, so nothing needs rejoining: Ren'Py indexes every
`.rpa` in the game directory and merges them into one archive. All 921 script entries and 320 asset entries were
verified byte-for-byte against the original archives while splitting.

The engine, `lib/` and `renpy/` are the same Ren'Py 7 files the other builds in this repo already carry, so they
are stored once and shared.

Note: jsDelivr refuses files over 20 MB, so these are for download, not CDN/browser play.

All credit goes to the mod's creators. Not affiliated with Team Salvato.
