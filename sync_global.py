#!/usr/bin/env python3
"""
sync_global.py — overlay Global official master.mdb EN over hachimi-tl-gemini-horses
Priority on Flagship:  SD (cat 48) > Global > UmaTL > Gemini
cat47 skill names:     Flagship uses Global > UmaTL > Gemini.
                       community/lore keep their UmaTL names.
All other categories:  Global > UmaTL > Gemini (UmaTL/Gemini already baked into repo).

Global master is plain SQLite (no key) — bundles via meta are UNBLOCKED via
Global sqlite3mc chacha20 33B key (Frida hook, see tools/umamusu-utils/scripts/decrypt_global_meta.py),
so this script handles master-derived dicts only: text_data_dict, character_system_text_dict, race_jikkyo_*.
Bundles (story/home/lyrics) read from local Persistent/dat via storage/meta_global_plain.db.

Usage:
  python sync_global.py              # overlay from default Global install
  python sync_global.py --dry-run    # report only
  python sync_global.py --global-master "D:\\Global\\master.mdb"
"""
import argparse, json, os, re, sqlite3, shutil, subprocess
from pathlib import Path

GEMINI_DIR = Path(__file__).parent / "localized_data"
HACHIMI_DIR = Path(r"G:\Games\steamapps\common\UmamusumePrettyDerby_Jpn\hachimi\localized_data_1")
GLOBAL_MASTER_DEFAULT = Path(r"G:\Games\steamapps\common\UmamusumePrettyDerby\UmamusumePrettyDerby_Data\Persistent\master\master.mdb")
CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")

# Local slot-fit pins: official Global strings that do NOT fit the JP UI frame.
# The tutor bubble in the Horseshoe Exchange menu is a fixed multi-line label,
# so the official one-line Global text is clipped; keep manual breaks instead.
# Applied after the overlay so every Global sync preserves them.
PINNED_CST = {
    (9001, 250000): "Here, you can exchange excess Support\nCards for Cleats. Those Cleats can then be\nexchanged for various items.",
    (9001, 250001): "Here, you can exchange excess Star Pieces\nfor Clovers. Those Clovers can then be\nexchanged for various items.",
}
PIN_KEYS = {(str(c), str(v)) for (c, v) in PINNED_CST}

# Slot-fit rule for text_data: when our value carries a manual $(scale NN) or
# $(afit ...) dynamic-fit tag and the official Global string does not, the
# official string would overflow the JP frame. Keep ours.
SCALE_RE = re.compile(r"\$\((?:scale|afit|ho|vo|ls|nb|anchor|ub|minw|minh)\b[^)]*\)")

# Character-specific trainer honorifics ("Tore-san", "Tore-pi", "Tore-chan",
# "Tore-cchi", "Tore-kun", "Tore-sama", "Tore-dono", "Tore-senpai", etc.) must
# never be overwritten by Global's flattened "Trainer" or "T-Rain".
TRAINER_HONORIFIC_RE = re.compile(
    r"\bTore-(?:san|sama|chan|chaaan|kun|kuun|dono|senpai|pi|pipi|piyo|poyo|poyo-cchi|piii|cchi|cchi-poo|chin|than|saa+n+)\b"
)
GLOBAL_RETIRED_TRAINER_RE = re.compile(r"\bT-Rain(?:ster|-pi|ppi|yo|poyo|ee|i)?\b")

def pinned_scaled(old: str, new: str) -> bool:
    return bool(SCALE_RE.search(old or "")) and not SCALE_RE.search(new or "")

def pinned_trainer_honorific(old: str, new: str) -> bool:
    if not old:
        return False
    if TRAINER_HONORIFIC_RE.search(old) and not TRAINER_HONORIFIC_RE.search(new or ""):
        return True
    if GLOBAL_RETIRED_TRAINER_RE.search(new or ""):
        return True
    return False

UMATL_NAME_BRANCHES = {"community", "lore"}

def current_branch() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=Path(__file__).resolve().parent,
            text=True,
        ).strip()
    except Exception:
        return ""

def load_global_tables(global_master: Path):
    db = sqlite3.connect(str(global_master))
    cur = db.cursor()
    # text_data: (category, index) -> text
    cur.execute('SELECT category, "index", text FROM text_data')
    # Skip empty/NULL: Global uses "" for not-yet-localized rows; never blank good local EN
    g_text = {(r[0], r[1]): r[2] for r in cur.fetchall() if r[2]}
    # character_system_text: (character_id, voice_id) -> text
    cur.execute("SELECT character_id, voice_id, text FROM character_system_text")
    g_cst = {(r[0], r[1]): r[2] for r in cur.fetchall() if r[2]}
    # race jikkyo
    cur.execute("SELECT id, message FROM race_jikkyo_message")
    g_rjm = {r[0]: r[1] for r in cur.fetchall() if r[1]}
    cur.execute("SELECT id, message FROM race_jikkyo_comment")
    g_rjc = {r[0]: r[1] for r in cur.fetchall() if r[1]}
    db.close()
    return g_text, g_cst, g_rjm, g_rjc

def main():
    ap = argparse.ArgumentParser(description="Overlay Global official EN (SD top for cat48)")
    ap.add_argument("--global-master", type=Path, default=GLOBAL_MASTER_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-hachimi-sync", action="store_true", help="skip mirroring to hachimi/localized_data_1")
    ap.add_argument("--text-only", action="store_true", help="overlay text_data_dict only (leave cst + race commentary alone)")
    args = ap.parse_args()

    if not args.global_master.exists():
        print(f"Global master not found: {args.global_master}", flush=True)
        raise SystemExit(2)

    g_text, g_cst, g_rjm, g_rjc = load_global_tables(args.global_master)
    branch = current_branch()
    keep_umatl_names = branch in UMATL_NAME_BRANCHES
    print(f"Global master: text_data {len(g_text)} | cst {len(g_cst)} | rjm {len(g_rjm)} | rjc {len(g_rjc)}", flush=True)
    print("Priority: SD(cat48) > Global > UmaTL > Gemini  (cat48 SD bypass keeps 2127 SD numeric)", flush=True)
    if keep_umatl_names:
        print(f"cat47: keeping UmaTL skill names on branch '{branch}'", flush=True)
    if not args.dry_run:
        print("Meta bundles (story/home/lyrics) UNBLOCKED - Global meta via libnative chacha20 33B key, see tools/umamusu-utils/scripts/decrypt_global_meta.py", flush=True)

    # Targets: hachimi-tl-gemini-horses + optional hachimi mirror
    targets = [GEMINI_DIR]
    if not args.no_hachimi_sync and HACHIMI_DIR.exists():
        targets.append(HACHIMI_DIR)

    for base in targets:
        label = "hachimi-tl-gemini-horses" if base == GEMINI_DIR else "hachimi"
        # text_data_dict: nested {cat: {idx: text}}
        p = base / "text_data_dict.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            replaced = 0
            skipped_scaled = 0
            skipped_sd = 0
            skipped_names = 0
            jp_preserved = 0
            g_only = 0
            for (cat, idx), en in g_text.items():
                ck, ik = str(cat), str(idx)
                # SD bypass: never overwrite cat48 with Global prose
                if cat == 48:
                    skipped_sd += 1
                    continue
                # Community/Lore deliberately keep their UmaTL skill names.
                if keep_umatl_names and cat == 47:
                    skipped_names += 1
                    continue
                if not en:
                    continue  # Global empty = not localized; never blank local text
                if ck in d and ik in d[ck]:
                    if d[ck][ik] != en:
                        if pinned_scaled(d[ck][ik], en):
                            skipped_scaled += 1
                            continue
                        if pinned_trainer_honorific(d[ck][ik], en):
                            skipped_scaled += 1
                            continue
                        if not args.dry_run:
                            d[ck][ik] = en
                        replaced += 1
                elif ck in d:
                    # key missing -> JP-only preservation check: Global has it but local missing -> would be Global-only addition
                    # We preserve JP-only by NOT adding Global-only keys that don't exist locally
                    g_only += 1
                else:
                    g_only += 1
            # JP-only preservation: count master keys Global lacks (already in repo, keep them)
            # Not adding g_only keeps 43k JP-only intact
            print(f"[{label}] text_data: {replaced} Global>MT overwrites | {skipped_sd} cat48 SD-preserved | {skipped_names} cat47 UmaTL names kept | {skipped_scaled} scaled slot-fits kept | {g_only} Global-only skipped (JP-only kept)", flush=True)
            if not args.dry_run:
                # backup once
                bak = p.with_suffix(p.suffix + ".bak_global")
                if not bak.exists():
                    shutil.copy2(p, bak)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        # character_system_text_dict: {char_id: {voice_id: text}}
        p = None if args.text_only else base / "character_system_text_dict.json"
        if p and p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            repl = 0
            for (cid, vid), en in g_cst.items():
                ck, vk = str(cid), str(vid)
                if not en:
                    continue
                if (ck, vk) in PIN_KEYS:
                    continue
                if ck in d and vk in d[ck] and d[ck][vk] != en:
                    if pinned_trainer_honorific(d[ck][vk], en):
                        continue
                    if not args.dry_run:
                        d[ck][vk] = en
                    repl += 1
            pinned = 0
            for (cid, vid), text in PINNED_CST.items():
                ck, vk = str(cid), str(vid)
                if ck in d and vk in d[ck] and d[ck][vk] != text:
                    if not args.dry_run:
                        d[ck][vk] = text
                    pinned += 1
            print(f"[{label}] cst: {repl} Global>MT overwrites (JP-only preserved); {pinned} slot-fit pin(s)", flush=True)
            if not args.dry_run:
                bak = p.with_suffix(p.suffix + ".bak_global")
                if not bak.exists():
                    shutil.copy2(p, bak)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

        # race_jikkyo_message_dict: flat {id: text}
        for fname, gmap in ([] if args.text_only else [("race_jikkyo_message_dict.json", g_rjm), ("race_jikkyo_comment_dict.json", g_rjc)]):
            p = base / fname
            if not p.exists():
                continue
            d = json.loads(p.read_text(encoding="utf-8"))
            repl = 0
            for gid, en in gmap.items():
                if not en:
                    continue
                k = str(gid)
                if k in d and d[k] != en:
                    if not args.dry_run:
                        d[k] = en
                    repl += 1
            print(f"[{label}] {fname}: {repl} Global>MT overwrites", flush=True)
            if not args.dry_run and repl:
                bak = p.with_suffix(p.suffix + ".bak_global")
                if not bak.exists():
                    shutil.copy2(p, bak)
                p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    if args.dry_run:
        print("dry-run: no files written", flush=True)
    else:
        print("done - run `python sync_umatl.py --regen-index` and `git diff --stat` to verify", flush=True)

if __name__ == "__main__":
    main()
