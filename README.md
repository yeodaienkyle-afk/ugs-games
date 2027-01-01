# ugs-games

Big game builds for the ugs hub, kept out of `ugs-singlefile` so that repo stays lean and jsdelivr stays happy.

Each mod keeps the same folder name it had in `ugs-singlefile`, so links only change the repo segment:

| game | folder |
| --- | --- |
| Because I Like Pink and Blue | `dokidoki/BecauseIlikePinkandBlue-Renpy7Mod/` |
| A Life With You 4.2.0 (hotfix v3) | `alifewithyou/aLifeWithYou-4.2.0-Py2-Renpy7Mod/` |
| DDLCHTSHITPOST | `ddlchtshitpost/DDLCHTSHITPOST-Renpy7Mod/` |
| SAVE The Literature Club 1.0.0 | `savetheliteratureclub/SAVETheLiteratureClub-1.0.0/` |
| SelfEmbodiment 1.0 | `selfembodiment/SelfEmbodiment-1.0-Renpy7Mod/` |
| Doki Doki Fine Date | `dokidokifinedate/DokiDokiFineDate-Renpy7Mod/` |
| World of Dreams: Act 1 v1.4 | `worldofdreams/World Of Dreams Version 1.4/` |
| Doki Doki Salv Remake DDMC 1.2 | `dokidokisalvremake/DokiDokiSalvRemakeFINALDDMC-ReleaseDDMC1.2-Renpy7Mod/` |
| Hey Dadsuki, Actions have Consequences! | `dadsuki-actions-have-consequences/` |
| Purist Mod 1.1.1 (game folder, not a full build) | `puristmod/PuristMod-1.1.1-Renpy7Mod/` |
| DDSDR 1.0.1 | `ddsdr/DDSDR-1.0.1-Renpy7Mod/` |
| Sans DDLC Revived 1.0.1 | `sansddlcrevived/SANS_DDLC_REVIVED-1.0.1-Renpy7Mod/` |
| Savior's MeTa - Complete Mod (game folder, not a full build) | `saviormeta/DDLC_Savior's_MeTa-Complete-Mod/` |
| TGE Complete (project folder, not a full build) | `tge/TGE-Complete/` |

Both are full PC releases (Windows, macOS, Linux). Download the folder, unpack it, and run the launcher inside.

In each build the release's single big asset archive (`game/mod_assets.rpa`) is split into parts under
95 MB (`mod_assets.rpa`, `mod_assets2.rpa`, …) to fit GitHub's 100 MB per-file cap. Ren'Py indexes every
`.rpa` in the game directory and merges them, so the parts load as one archive and nothing needs rejoining.

Purist Mod is the exception in this repo: it ships as a game folder rather than a standalone build, so
`puristmod/PuristMod-1.1.1-Renpy7Mod/game/` holds the release's files as published and goes on top of a fresh
DDLC install. Its `images.rpa` (327 MB) and `audio.rpa` (152 MB) are split the same way, into 11 and 6 parts.

Original single-zip downloads live as release assets on `ugs-singlefile`:

- https://github.com/yeodaienkyle-afk/ugs-singlefile/releases/tag/pinkblue-v1
- https://github.com/yeodaienkyle-afk/ugs-singlefile/releases/tag/alife-v4.2.0
- https://github.com/yeodaienkyle-afk/ugs-singlefile/releases/tag/poland-v0.9.0

All credit for the mods goes to their creators. Not affiliated with Team Salvato.
