# DDSDR 1.0.1

A Doki Doki Literature Club Ren'Py 7 mod release for Windows, macOS and Linux.

- source zip: https://www.mediafire.com/file/gxbtf0v95rzrn43/DDSDR-1.0.1-Renpy7Mod.zip/file

`DDSDR-1.0.1-Renpy7Mod/` is the complete PC release copied out of the official zip. Download the folder,
unpack it, and run the launcher inside (`DDSDR.exe`, the `.app`, or `LinuxLauncher.sh`).

The game's `mod_assets.rpa` was 824.6 MB, so it is split into `mod_assets.rpa` and `mod_assets2.rpa` …
`mod_assets21.rpa`, each around 40 MB. Ren'Py indexes every `.rpa` in the game directory and loads the parts
as one archive, so no rejoining is needed. All 2691 archive entries were verified byte-for-byte while
splitting. `scripts.rpa` (39 MB) is unchanged.

The engine, `lib/` and `renpy/` are the same Ren'Py 7 files the other builds in this repo already carry, so
they are stored once and shared.

Note: jsDelivr refuses files over 20 MB, so these are for download, not CDN/browser play.

All credit goes to the mod's creators. Not affiliated with Team Salvato.
