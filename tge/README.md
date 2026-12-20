# TGE Complete

A Doki Doki Literature Club mod project, shared as a Google Drive folder.

- source folder: https://drive.google.com/drive/folders/16R_Ky8i8jVVyXhTdCnFnyfrXBbdEF2A9

## What this is

`TGE-Complete/game/` is the whole Drive folder copied out as-is: 552 files, 442 MB. Unlike the other
folders in this repo it is not a packaged release and has no engine. It is the mod's `game` folder, with
Ren'Py `.rpy` sources instead of compiled `.rpyc` files:

- `*.rpy` at the root: `script.rpy`, `act-one.rpy`, `act-two.rpy`, `definitions.rpy`, `a2definitions.rpy`,
  `screens.rpy`, `gui.rpy`, `poems.rpy`, `time_of_day.rpy` and the rest
- `mod_assets/` (backgrounds, CGs, animations, sound, fonts), `character-images/` (layered sprites per
  girl plus their `chardefinitions_*.rpy`), `A2/` (Art, Music, Sound, `BKANT.TTF`)
- `poemwords*.txt`
- `the_lock.7z`, which is password protected; it is kept exactly as shared and was not opened

To try it, copy everything inside `game/` into the `game` folder of a fresh DDLC install, overwrite when
asked, and launch DDLC; Ren'Py compiles the `.rpy` sources on first run. There is no `options.rpy` in the
folder, so it relies on the base install for that.

All credit goes to the mod's creators. Not affiliated with Team Salvato.
