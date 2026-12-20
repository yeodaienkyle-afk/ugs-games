# Purist Mod 1.1.1

A Doki Doki Literature Club mod by the Purist Mod team.

- source zip: https://drive.google.com/file/d/1efoDS34hklUjg3v_mRmYfDxhW03y2zdh/view

## The build

`PuristMod-1.1.1-Renpy7Mod/game/` is the mod exactly as published: the contents of the zip's
`Purist Mod Release v1.1.1/` folder. That release is a game folder, not a standalone build, so it goes on top of
a fresh DDLC install: copy everything inside `game/` into DDLC's `game` folder, overwrite when asked, and run
DDLC. The release's own `README.txt` says the same.

Two archives were over GitHub's 100 MB per-file cap, so they are stored as parts in the same directory:

- `images.rpa` → `images.rpa`, `images2.rpa` … `images6.rpa` (6 parts, 19–63 MB each)
- `audio.rpa` → `audio.rpa`, `audio2.rpa`, `audio3.rpa` (3 parts, 32–62 MB each)

Every part is a complete RPA-3.0 archive with its own index, so nothing needs rejoining: Ren'Py indexes every
`.rpa` in the game directory and merges them into one archive. All 602 image entries and 92 audio entries were
verified byte-for-byte against the original archives while splitting.

`fonts.rpa`, `scripts.rpa`, `README.txt` and the 28 loose `.rpyc` files are byte-identical to the release.

Note: jsDelivr refuses files over 20 MB, so the image and audio archives are for download, not direct CDN play.
Browser play needs the pieces under `chunks/puristmod/` (raw 19.5 MB pieces of `images.rpa` and `audio.rpa`).

All credit goes to the mod's creators. Not affiliated with Team Salvato.
