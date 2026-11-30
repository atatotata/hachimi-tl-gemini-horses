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

## Quick Tips

- **Upgrading & text/UI looks weird?** Delete `assets/textures`, `assets/atlas`, and `assets/movies` in your `hachimi/localized_data_N` folder (keep `includes_*`) and re-update.
- **Slow updater or manual install?** Grab the plug-and-play [release zips](https://github.com/atatotata/hachimi-tl-gemini-horses/releases/latest) with zero re-download required.
- **Switching flavors?** Just select another flavor in Hachimi's repo menu anytime.
