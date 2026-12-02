# hachimi-tl-gemini-horses

The whole JP game in English for Hachimi. Fast, complete, and updated with the latest content.

## Quick Setup

Paste this into Hachimi's **Translations Meta URL**, pick your flavor, and update:
protip: pick the [SLOW] one, it has everything.
```
https://raw.githubusercontent.com/atatotata/hachimi-tl-gemini-horses/main/meta.json
```

## Flavors

- **Flagship**: Official Global text + exact skill math + AI gaps (Recommended).
- **Community**: Classic fan wording + skill numbers, zero Global text.
- **Lore**: Plain skill text without formulas/numbers (pure vibes).
- **Full-slim**: All text + daily UI pictures (~60 MB, snappy).
- **Full**: Everything above + all UI atlases, textures, and movie (~435 MB).

## Translation priority

- **Skill descriptions** (`cat48`): SD math > Global > UmaTL > Gemini.
- **Skill names** (`cat47`): Global > UmaTL > Gemini on Flagship; Community and Lore keep UmaTL names.
- **Trait names** (`cat147`): Global > UmaTL > Gemini on Flagship; Community and Lore keep UmaTL names.
- **Condition names and text** (`cat142` / `cat143`): Global > UmaTL > Gemini on Flagship; Community and Lore keep UmaTL.
- **Trainer honorifics & nicknames**: Preserved across all branches on the literal romaji `Tore-` stem (`Tore-san`, `Tore-kun`, `Tore-chan`, `Tore-sama`, `Tore-dono`, `Tore-senpai`, Helios `Tore-pi`, Transcend `Tore-chan`, Vivlos `Tore-cchi`) plus character-specific terms (`Big Brother`, `Big Bro`, `guinea pig`, `Teach`, `my liege`, `my King`). Enforced in CI by `tools/master_translate/guard_trainer_honorifics.py`.
- **Everything else**: Global > UmaTL > Gemini.
- **Automatic UmaTL sync** (`sync_umatl.py`, scheduled workflow): on Flagship branches (main, full, full-slim) it only adds new keys and never rewrites existing lines when the Global master is not available (as on the CI runner). Lines carrying `$(scale NN)` or `Tore-*` are never overwritten on any branch's dictionaries.

## Global update workflow

Maintainer notes for pulling in a Global patch without breaking the rules above. Run from `tools/` (local only; Global files are not on the CI runner).

1. **Diff the masters.** Compare the live `UmamusumePrettyDerby\UmamusumePrettyDerby_Data\Persistent\master\master.mdb` with the snapshot `tools/umamusu-utils/storage/master_global.mdb`. Adopt only rows that are new or reworded in Global and differ from ours.
2. **Never overwrite:**
   - `cat48` skill descriptions.
   - Rolling event-tutorial slots (`cat63`, `cat61`-`66`, `cat90`), except targeted term changes.
   - Rows where ours carries trainer honorifics (`Tore-*`, `Teach`, `Big Brother`, `Big Bro`, `guinea pig`, `Prez`, `my liege` / `King` / `lord`). Global flattens them.
3. **Keep the formatting.** Existing `$(scale NN)` / Hachimi display tags stay as the prefix. `cst` lines wrap to 3 lines max at 42 columns, with `$(scale NN)` down to 70.
4. **Normalise newlines.** Global SQLite text can contain a literal `\n`; turn it into a real newline.
5. **Stories need care.** Do **not** run `tools/umamusu-utils/scripts/sync_global_story.py` as a blanket overlay: it rewrites ~10k timelines, drops `choice_data_list` / `color_text_info_list`, breaks spacing and flattens `Tore-*`. Instead:
   - Copy the live `Persistent\meta` over `storage/meta_global`, then run `decrypt_global_meta.py` to refresh `meta_global_plain.db`.
   - Harvest only the timelines that changed and apply them with JP-aligned `Tore-*` restoration.
   - Keep the choices/plates policy and collapse stray blank wrap lines.
6. **Guard and index.** Run `guard_literal_newlines.py`, `guard_excluded_keys.py --ci` and `guard_trainer_honorifics.py --ci` (all in `tools/master_translate/`), then `py -3.12 sync_umatl.py --regen-index`. Use Python 3.12: 3.13 has no `blake3`, so the hashes come out wrong.
7. **Ship.** Commit `main`, propagate to `full`, `full-slim`, `community` and `lore` (the last two keep UmaTL `cat47` names), mirror to `hachimi\localized_data_1` with `robocopy`, and check CI.

Batch translation (`translate_newstories.py`, `translate_master.py`, `enrich_voice_bible.py`) runs on `antigravity/gemini-4-hydrogen-low` at low effort. Reasoning tokens count against `max_tokens`, so a tiny limit (e.g. 64) can come back empty; the batch scripts use large limits.

## Quick Tips

- **Upgrading & text/UI looks weird?** Delete `assets/textures`, `assets/atlas`, and `assets/movies` in your `hachimi/localized_data_N` folder (keep `includes_*`) and re-update.
- **Slow updater or manual install?** Grab the plug-and-play [release zips](https://github.com/atatotata/hachimi-tl-gemini-horses/releases/latest) with zero re-download required.
- **Switching flavors?** Just select another flavor in Hachimi's repo menu anytime.
