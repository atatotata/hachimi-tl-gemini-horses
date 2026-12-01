#!/usr/bin/env python3
"""
sync_umatl.py

Gracefully synchronizes and overlays curated human translations from upstream
UmaTL (hachimi-tl-en-sd) on top of the hachimi-tl-gemini-horses base repository.

Translation priority:
  Flagship (main, full, full-slim):
    cat48 skill descriptions: SD math > Global > UmaTL > Gemini
    cat47 skill names:        Global > UmaTL > Gemini
    all other text/voice:     Global > UmaTL > Gemini
  Community / Lore:
    cat47 skill names:        UmaTL > Gemini > Japanese

  This sync still applies UmaTL to files Global does not cover, but on Flagship
  it never overwrites an existing text_data value or voice line when Global
  has that key. cat48 is always left alone so the SD skill numbers stay intact.

Workflow:
  - Fetches upstream UmaTL index.json (list of {path, hash, size})
  - Checks for updated files using cached upstream BLAKE3 hashes
  - Deep-merges dictionary tables (text_data_dict, character_system_text_dict, localize_dict, etc.)
  - Directly replaces story / home timelines and texture diffs that UmaTL has curated
  - Leaves our machine-translated support card stories & master strings untouched if UmaTL lacks them
  - Automatically regenerates index.json manifest in official Hachimi BLAKE3 schema
"""

import os
import re
import sys
import json
import pathlib
import sqlite3
import argparse
import subprocess
import urllib.request
import urllib.error

try:
    import blake3
    def hash_file(data: bytes) -> str:
        return blake3.blake3(data).hexdigest()
except ImportError:
    import hashlib
    def hash_file(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

DEFAULT_UPSTREAM_INDEX = "https://raw.githubusercontent.com/UmaTL/hachimi-tl-en-sd/release/index.json"
CACHE_FILE = ".upstream_cache.json"
GLOBAL_MASTER = pathlib.Path(
    r"G:\Games\steamapps\common\UmamusumePrettyDerby\UmamusumePrettyDerby_Data\Persistent\master\master.mdb"
)
GLOBAL_FIRST_BRANCHES = {"main", "full", "full-slim"}
JP_RE = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")

DICT_FILES = {
    "text_data_dict.json",
    "character_system_text_dict.json",
    "localize_dict.json",
    "hashed_dict.json",
    "race_jikkyo_comment_dict.json",
    "race_jikkyo_message_dict.json",
}

EXCLUDED_KEYS_PATH = (
    pathlib.Path(__file__).resolve().parent
    / "tools"
    / "master_translate"
    / "excluded_keys.json"
)

# Local pinned overrides: applied AFTER upstream merge so deliberate local
# fixes survive the weekly sync (upstream wins by default in merge_*_dict).
# Format: {rel_path: {key: value}} — text_data uses "cat/idx" compound keys.
PINNED_OVERRIDES = {
    "localize_dict.json": {
        # Horseshoe Exchange menu: official Global says "Cleats" in the tutor
        # bubble but "Horseshoes" on the button - keep our unified "Cleats".
        "Shop0149": "$(scale 90)Exchange Cleats",
        "Shop0129": "Cleats",
        "Outgame0165": "You've received the following cleats \nfrom converting your support cards",
        # "Transfer Requests" (17 chars) clips in the Veterans menu button
        "TransferEvent0001": "Transfers",
        # "Team Formation" (14 chars + $(nb) prefix) clips in Veterans submenu button
        # Shortened to "Teams" so both Veterans buttons fit cleanly
        "TeamBuilding424002": "Teams",
        "TeamStadium352002": "Teams",
        "Home0028": "Teams",
        "SingleModeScenarioTeamRace0093": "Teams",
        # Racecourse card labels overflow their slots ("Sapporo Racecourse"
        # clips to "Sapporo Racecours") — short names fit everywhere used
        "Outgame511037": "Nakayama RC",
        "Outgame511038": "Tokyo RC",
        "Outgame511039": "Chukyo RC",
        "Outgame511040": "Kyoto RC",
        "Outgame511041": "Hanshin RC",
        # Slot-fit fixes (EN runs longer than the JP frames) - do not revert
        "TrainingRoadmap688011": "Delete",
        "TrainingRoadmap688131": "Visible",
        "TrainingRoadmap688128": "P2",
        "TrainingRoadmap688130": "2nd",
        "TrainingRoadmap688017": "Edit Targets",
        "TrainingRoadmap688090": "Create from Others",
        "TrainingRoadmap688023": "Training\nPlan Sheet",
        "TrainingRoadmap661017": "Target",
        "TrainingRoadmap661039": "Target",
        "FactorResearch408007": "Assignments",
        "FactorResearch408006": "Res. Pt",
        "FactorResearch408003": "Res. Gauge",
        # Club screen gag - do not revert (whale emoji tofu'd: game font has no emoji glyphs)
        "Circle0271": "Too Cool for a Club",
    },
    "text_data_dict.json": {
        # Same overflow fix for the track-name keys (cats 31/34 + 434 live list)
        "31/10001": "Sapporo RC", "31/10002": "Hakodate RC",
        "31/10003": "Niigata RC", "31/10004": "Fukushima RC",
        "31/10005": "Nakayama RC", "31/10006": "Tokyo RC",
        "31/10007": "Chukyo RC", "31/10008": "Kyoto RC",
        "31/10009": "Hanshin RC", "31/10010": "Kokura RC",
        "31/10101": "Oi RC", "31/10103": "Kawasaki RC",
        "31/10104": "Funabashi RC", "31/10105": "Morioka RC",
        "34/10001": "Sapporo RC", "34/10002": "Hakodate RC",
        "34/10003": "Niigata RC", "34/10004": "Fukushima RC",
        "34/10005": "Nakayama RC", "34/10006": "Tokyo RC",
        "34/10007": "Chukyo RC", "34/10008": "Kyoto RC",
        "34/10009": "Hanshin RC", "34/10010": "Kokura RC",
        "34/10101": "Oi RC", "34/10103": "Kawasaki RC",
        "34/10104": "Funabashi RC", "34/10105": "Morioka RC",
        "34/10201": "Longchamp RC",
        "434/351": "Nakayama RC",
    },
    "character_system_text_dict.json": {
        # Home balloon is narrower than story boxes (~32 cols): rewrap to fit
        "1032/900012": ("Could you call an\nUmamusume over? Oh,\n"
                        "nothing to worry about—\nI just need a hand."),
    },
}

# Canonical horse-name spellings (JRA/official). Re-applied after every
# upstream merge so MT-era misspellings can never creep back in via sync.
# Longest-first ordering matters ("Karen-chan" before bare "Karen").
CANONICAL_NAMES = [
    ("Karen-oneechan", "Curren-oneechan"),
    ("Karen-chan", "Curren-chan"),
    ("KarenChan", "CurrenChan"),
    ("Karen's", "Curren's"),
    ("Karens", "Currens"),
    ("Karen Bouquet", "Curren Bouquet"),
    ("Matikane Tannhäuser", "Matikanetannhauser"),
    ("Matikane Tannhauser", "Matikanetannhauser"),
    ("T. M. Opera O", "T.M. Opera O"),
    ("TM Opera O", "T.M. Opera O"),
    ("Blast One Piece", "Blast Onepiece"),
    ("Orfèvre", "Orfevre"),
    ("Chronogenesis", "Chrono Genesis"),
    ("Tani no Gimlet", "Tanino Gimlet"),
    ("Dearing Tact", "Daring Tact"),
    ("Mejiro Ardenn", "Mejiro Ardan"),
    ("KS Miracle", "K.S.Miracle"),
    ("K.S. Miracle", "K.S.Miracle"),
    ("Karston Light O", "Calstone Light O"),
    ("Tousen Jordan", "Tosen Jordan"),
    ("Title Holder", "Titleholder"),
    ("Bitter Glaçon", "Bitter Glasse"),
    ("Venus Paques", "Venus Park"),
    ("Tucker Blair", "Tucker Brine"),
    ("Tucker Bryne", "Tucker Brine"),
    ("Tucker Blind?", "Tucker Brine?"),
    ("Seeking The Pearl", "Seeking the Pearl"),
    ("May Satake", "Mei Satake"),
    # NPC personal names: given-name-first (Global-style). Global ships every
    # NPC it has as given-first (Tazuna Hayakawa, Etsuko Otonashi, Riko
    # Kashimoto); these four have no Global row and follow the same rule.
    ("Satake Mei", "Mei Satake"),
    ("Tsurugi Suzuka", "Ryoka Tsurugi"),
    ("Suzuka Tsurugi", "Ryoka Tsurugi"),
    ("Tsurugi Ryoka", "Ryoka Tsurugi"),
    ("Takeshi Hoshina", "Kiyoko Hoshina"),
    ("Hoshina Kiyoko", "Kiyoko Hoshina"),
    ("Hoshina Keiko", "Kiyoko Hoshina"),
    ("Keiko Hoshina", "Kiyoko Hoshina"),
    ("Kenko Hoshina", "Kiyoko Hoshina"),
    ("Hayakawa Tazuna", "Tazuna Hayakawa"),
    ("Kashimoto Riko", "Riko Kashimoto"),
    ("Rigauntona", "Rigantona"),
    ("Mejirodobel", "Mejiro Dober"),
    ("Cheval grand", "Cheval Grand"),
    ("HIshi Miracle", "Hishi Miracle"),
    ("Fenomono", "Fenomeno"),
    ("Minining Ticket", "Winning Ticket"),
    ("Reporter Otome", "Reporter Otonashi"),
    ("Chairwoman Akikawa", "Director Akikawa"),
    ("Chairman Akikawa", "Director Akikawa"),
    # Global never says "Chairwoman"/"chairwoman" (0 hits in text_data,
    # character_system_text and 9,230 harvested EN stories). Plates are
    # "Director Akikawa" (1,333) and bare address is "Director" (269).
    ("Chairwoman", "Director"),
    ("chairwoman", "director"),
    # Trainer address: keep the JP/UmaTL flavour as literal romaji nicknames on
    # the "Tore-" stem (user decision, 2026-11-16). Plain トレーナー stays
    # "Trainer"; only honorific forms get a nickname. Order matters: possessives
    # and longer forms first.
    ("Trainer-san's", "Tore-san's"),
    ("Trainer-sama's", "Tore-sama's"),
    ("Trainer-chan's", "Tore-chan's"),
    ("Trainer-kun's", "Tore-kun's"),
    ("Trainer-dono's", "Tore-dono's"),
    ("Trainer-senpai's", "Tore-senpai's"),
    ("Trainer-san", "Tore-san"),
    ("Trainer-sama", "Tore-sama"),
    ("Trainer-chan", "Tore-chan"),
    ("Trainer-kun", "Tore-kun"),
    ("Trainer-dono", "Tore-dono"),
    ("Trainer-senpai", "Tore-senpai"),
    # トレぴ (Daitaku Helios). UmaTL ships "Trai-pi"; Global ships "T-Rain";
    # we use the literal romaji "Tore-pi" (and "Tore-pipi", "Tore-poyo").
    ("Trai-pippi", "Tore-pipi"),
    ("Trai-pi", "Tore-pi"),
    ("T-Rainppi", "Tore-pipi"),
    ("T-Rain-pi", "Tore-pipi"),
    ("T-Rainpoyo", "Tore-poyo-cchi"),
    ("T-Rainyo", "Tore-piyo"),
    ("T-Rainee", "Tore-piii"),
    ("T-Raini", "Tore-piii"),
    ("T-Rain", "Tore-pi"),
    ("DJ T-Rainster", "DJ Trainer"),
    ("Trai-poyo-check", "Tore-poyo-check"),
    ("Trai-poyo", "Tore-poyo"),
    ("Train-poyo", "Tore-poyo"),
    ("Trainer-poyo", "Tore-poyo"),
    ("Trainer-pi", "Tore-pi"),
    ("Train-pi", "Tore-pi"),
    ("Trainer-P", "Tore-pi"),
    ("Train-P", "Tore-pi"),
    ("Trai-P", "Tore-pi"),
    ("Trai-chan", "Tore-chan"),
    ("Train-chan", "Tore-chan"),
    ("Tray-chan", "Tore-chan"),
    ("Tra-chan", "Tore-chan"),
    ("Trai-nee", "Tore-chan"),
    ("Trainer-cha~n", "Tore-chaaan"),
    ("Trainer-chaaan", "Tore-chaaan"),
    ("Trainer-kuun", "Tore-kuun"),
    ("Trainer-saaaaaannn", "Tore-saaaaaannn"),
    ("Trainer-saaaaaaaan", "Tore-saaaaaaaan"),
    ("Trainer-saaaann", "Tore-saaaann"),
    ("Trainer-saaann", "Tore-saaann"),
    ("Trainer-saaaan", "Tore-saaaan"),
    ("Trainer-saaan", "Tore-saaan"),
    ("Trainer-than", "Tore-than"),
    ("Trainy-chan", "Tore-chan"),
    ("Trainer-cchi", "Tore-cchi"),
    ("Trainer-chi", "Tore-cchi"),
    ("Trai-cchi", "Tore-cchi"),
    ("Trai-chi", "Tore-cchi"),
    ("Trai-ny", "Tore-cchi"),
    ("Train-y", "Tore-cchi"),
    ("Tray-nay", "Tore-cchi"),
    ("Line Craft", "Rhein Kraft"),
    ("St Lite", "Saint Lite"),
    ("Karen", "Curren"),
]
_MACHAN_RX = None


def apply_canonical_names(dest_tl) -> int:
    """Enforces CANONICAL_NAMES across all JSON content. Returns fix count."""
    global _MACHAN_RX
    import re as _re
    if _MACHAN_RX is None:
        _MACHAN_RX = _re.compile(r"(?<!Aston )Machan")
    fixed = 0
    for root, _, files in os.walk(dest_tl):
        for file in files:
            if not file.endswith(".json"):
                continue
            p = pathlib.Path(root) / file
            try:
                t = p.read_text(encoding="utf-8")
            except OSError:
                continue
            orig = t
            for old, new in CANONICAL_NAMES:
                if old in t:
                    t = t.replace(old, new)
                    fixed += 1
            m = len(_MACHAN_RX.findall(t))
            if m:
                t = _MACHAN_RX.sub("Ma-chan", t)
                fixed += m
            if t != orig:
                p.write_text(t, encoding="utf-8", newline="\n")
    return fixed

def _load_media_dirs(repo_root: pathlib.Path) -> tuple:
    """Reads the `.full_media` sentinel (one allowed dir per line, `#` comments).

    Returns an empty tuple when the sentinel is absent (text-only mode) or lists
    nothing usable. Sprite atlases and movies are never allowed (see callers).
    """
    sentinel = repo_root / ".full_media"
    if not sentinel.exists():
        return ()
    try:
        return tuple(
            line.strip().rstrip("/")
            for line in sentinel.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        )
    except OSError:
        return ()

def _media_allowed(rel_path: str, media_dirs: tuple) -> bool:
    return bool(media_dirs) and any(
        rel_path == d or rel_path.startswith(d + "/") for d in media_dirs
    )

def _never_dirs(media_dirs: tuple) -> set:
    """Dirs never indexed/synced — unless the sentinel opts in with +tokens.

    Background: sprite atlases broke stat numbers and movies are huge, so both
    stay out by default. A branch carrying the entire media package (with the
    upstream .json atlas manifests, which the old package lacked) opts in via
    `+atlas` / `+movies` lines in `.full_media`.
    """
    never = {"atlas", "movies"}
    if "+atlas" in media_dirs:
        never.discard("atlas")
    if "+movies" in media_dirs:
        never.discard("movies")
    return never

def apply_pinned_overrides(rel_path: str, local_data: dict) -> int:
    """Re-applies pinned local values after upstream merge. Returns count applied."""
    pins = PINNED_OVERRIDES.get(rel_path, {})
    applied = 0
    for key, value in pins.items():
        if "/" in key and rel_path in ("text_data_dict.json",
                                       "character_system_text_dict.json"):
            cat, idx = key.split("/", 1)
            if local_data.get(cat, {}).get(idx) != value:
                local_data.setdefault(cat, {})[idx] = value
                applied += 1
        else:
            if local_data.get(key) != value:
                local_data[key] = value
                applied += 1
    return applied

def fetch_url(url: str, timeout: int = 45) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "hachimi-tl-gemini-horses-sync/1.0 (https://github.com/atatotata/hachimi-tl-gemini-horses)"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()

def _current_branch() -> str:
    # GitHub Actions checks out a detached HEAD, so `git branch --show-current`
    # / `git rev-parse --abbrev-ref HEAD` both return "" (or "HEAD") in CI.
    # The workflow sets SYNC_BRANCH from github.ref_name; use it first.
    for key in ("SYNC_BRANCH", "GITHUB_REF_NAME", "GITHUB_HEAD_REF"):
        value = os.environ.get(key, "").strip()
        if value and value != "HEAD":
            return value
    try:
        branch = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=pathlib.Path(__file__).resolve().parent,
            text=True,
        ).strip()
        return "" if branch == "HEAD" else branch
    except Exception:
        return ""


def load_global_text() -> dict:
    """Return Global master text_data as {cat: {index: text}}, excluding cat48."""
    if not GLOBAL_MASTER.exists():
        return {}
    try:
        conn = sqlite3.connect(str(GLOBAL_MASTER))
        rows = conn.execute("SELECT category, [index], text FROM text_data").fetchall()
        conn.close()
    except sqlite3.Error as exc:
        print(f"  WARNING: cannot read Global master: {exc}", file=sys.stderr)
        return {}
    out = {}
    for cat, idx, text in rows:
        if int(cat) == 48 or not text or not str(text).strip():
            continue
        out.setdefault(str(cat), {})[str(idx)] = text
    return out


def load_global_cst_keys() -> set[tuple[str, str]]:
    """Keys covered by a non-empty Global voice line."""
    if not GLOBAL_MASTER.exists():
        return set()
    try:
        conn = sqlite3.connect(str(GLOBAL_MASTER))
        rows = conn.execute(
            "SELECT character_id, voice_id FROM character_system_text "
            "WHERE text IS NOT NULL AND trim(text) <> ''"
        ).fetchall()
        conn.close()
    except sqlite3.Error as exc:
        print(f"  WARNING: cannot read Global cst keys: {exc}", file=sys.stderr)
        return set()
    return {(str(c), str(v)) for c, v in rows}


def _strip_scale(text: str) -> str:
    return re.sub(r"^(?:\$\([^)]+\)\s*)+", "", str(text))


_PROTECTED_VALUE_RE = re.compile(
    r"\$\((?:scale|afit|ho|vo|ls|nb|anchor|ub|minw|minh)\b[^)]*\)|Tore-",
    re.IGNORECASE,
)


def _is_protected_value(text: object) -> bool:
    return bool(text and _PROTECTED_VALUE_RE.search(str(text)))


def _cat47_matches(local_data: dict, global_text: dict) -> tuple[int, int, int]:
    local = local_data.get("47", {})
    glob = global_text.get("47", {})
    exact = sum(1 for k, v in glob.items() if local.get(k) == v)
    norm = sum(1 for k, v in glob.items() if _strip_scale(local.get(k, "")) == v)
    return exact, norm, len(glob)


def merge_text_data_dict(local_data: dict, upstream_data: dict,
                         protect_global: bool = False,
                         global_text: dict | None = None,
                         preserve_existing: bool = False) -> tuple[int, int]:
    """Merge upstream text_data, protecting Global/curated rows on Flagship.

    On Flagship branches, existing local values are never overwritten by
    UmaTL. This is the safe fallback in CI, where the Global master is not
    checked out: the repo already contains Global-adopted rows, $(scale) pins,
    Tore-* honorifics and house-confirmed wording. Empty/Japanese local
    values are still filled from Global when that master is available.
    cat48 is skipped entirely so SD skill descriptions keep their numbers.
    """
    updated = 0
    added = 0
    global_text = global_text or {}
    for cat, entries in upstream_data.items():
        cat_str = str(cat)
        # SD cat48 owns the skill math; UmaTL must never replace it.
        if cat_str == "48":
            continue
        if cat_str not in local_data:
            local_data[cat_str] = {}
        for idx, text in entries.items():
            idx_str = str(idx)
            if not text or not str(text).strip():
                continue
            g_text = global_text.get(cat_str, {}).get(idx_str)
            if protect_global and g_text and str(g_text).strip():
                if idx_str in local_data[cat_str]:
                    current = local_data[cat_str][idx_str]
                    if not str(current).strip() or JP_RE.search(str(current)):
                        local_data[cat_str][idx_str] = g_text
                        updated += 1
                # Never add or overwrite upstream rows for Global-backed keys.
                continue
            if preserve_existing and idx_str in local_data[cat_str]:
                # Flagship fallback (no Global master): the committed value is
                # curated (Global, scale-tagged, Tore-*, house convention).
                continue
            if idx_str in local_data[cat_str] and _is_protected_value(local_data[cat_str][idx_str]):
                # Never overwrite $(scale ...), $(afit ...), or Tore-* rows even if absent from Global.
                continue
            if idx_str in local_data[cat_str]:
                if local_data[cat_str][idx_str] != text:
                    local_data[cat_str][idx_str] = text
                    updated += 1
            else:
                local_data[cat_str][idx_str] = text
                added += 1
    return updated, added

def merge_cst_dict(local_data: dict, upstream_data: dict,
                   protect_global: bool = False,
                   global_keys: set[tuple[str, str]] | None = None,
                   preserve_existing: bool = False) -> tuple[int, int]:
    """Merge upstream voice lines, protecting Global/curated rows on Flagship.

    On Flagship, the repo already carries Global wording with our own line
    wrapping. Existing rows are never replaced (Global master may be absent in
    CI); only new keys are added.
    """
    updated = 0
    added = 0
    global_keys = global_keys or set()
    for char_id, voice_entries in upstream_data.items():
        char_str = str(char_id)
        if char_str not in local_data:
            local_data[char_str] = {}
        for voice_id, text in voice_entries.items():
            v_str = str(voice_id)
            if not text or not str(text).strip():
                continue
            if protect_global and (char_str, v_str) in global_keys:
                continue
            if preserve_existing and v_str in local_data[char_str]:
                continue
            if v_str in local_data[char_str]:
                if local_data[char_str][v_str] != text:
                    local_data[char_str][v_str] = text
                    updated += 1
            else:
                local_data[char_str][v_str] = text
                added += 1
    return updated, added

def excluded_localize_keys() -> set[str]:
    """Localize keys that must never be shipped (Error 102)."""
    try:
        data = json.loads(EXCLUDED_KEYS_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return set()
    return set(data.get("localize_dict", []))


def prune_excluded_localize(dest_tl: pathlib.Path) -> int:
    """Remove Error-102 keys from the local localize dictionary."""
    keys = excluded_localize_keys()
    path = dest_tl / "localize_dict.json"
    if not keys or not path.exists():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    removed = [k for k in keys if k in data]
    if not removed:
        return 0
    for key in removed:
        del data[key]
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return len(removed)


def assert_no_excluded_localize(dest_tl: pathlib.Path) -> None:
    """Fail the sync if an Error-102 key survived any write path."""
    keys = excluded_localize_keys()
    path = dest_tl / "localize_dict.json"
    if not keys or not path.exists():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    present = sorted(k for k in keys if k in data)
    if present:
        raise SystemExit(
            "ERROR: Error-102 keys are still present in localize_dict.json: "
            + ", ".join(present)
        )


def merge_flat_dict(
    local_data: dict,
    upstream_data: dict,
    exclude_keys: set[str] | None = None,
    preserve_existing: bool = False,
) -> tuple[int, int]:
    """Merge flat string dictionaries; skip excluded and (on Flagship) existing keys.

    localize_dict and similar files carry $(scale) pins and curated wording that
    the CI runner cannot verify against Global master, so preserve them.
    """
    excluded = exclude_keys or set()
    updated = 0
    added = 0
    for k, v in upstream_data.items():
        if k in excluded:
            continue
        if v and str(v).strip():
            if k in local_data:
                if preserve_existing or _is_protected_value(local_data[k]):
                    continue
                if local_data[k] != v:
                    local_data[k] = v
                    updated += 1
            else:
                local_data[k] = v
                added += 1
    for key in excluded:
        local_data.pop(key, None)
    return updated, added

def _detect_branch() -> str:
    """Detect current git branch name."""
    import subprocess
    try:
        r = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
        return r.stdout.strip() or "main"
    except Exception:
        return "main"

def _validate_branch_urls(idx: dict, branch: str) -> dict:
    """Ensure base_url, zip_url, zip_dir match the current branch."""
    expected_base = f"https://raw.githubusercontent.com/atatotata/hachimi-tl-gemini-horses/{branch}/localized_data"
    expected_zip = f"https://codeload.github.com/atatotata/hachimi-tl-gemini-horses/zip/refs/heads/{branch}"
    expected_dir = f"hachimi-tl-gemini-horses-{branch}/localized_data"

    changed = []
    if idx.get("base_url") != expected_base:
        changed.append(f"base_url: {idx.get('base_url')} -> {expected_base}")
        idx["base_url"] = expected_base
    if idx.get("zip_url") != expected_zip:
        changed.append(f"zip_url: {idx.get('zip_url')} -> {expected_zip}")
        idx["zip_url"] = expected_zip
    if idx.get("zip_dir") != expected_dir:
        changed.append(f"zip_dir: {idx.get('zip_dir')} -> {expected_dir}")
        idx["zip_dir"] = expected_dir
    if changed:
        print(f"Auto-corrected branch URLs for '{branch}':")
        for c in changed:
            print(f"  {c}")
    return idx

def update_index_manifest(dest_tl: pathlib.Path, index_file: pathlib.Path) -> int:
    """Regenerates index.json using the official Hachimi list schema."""
    branch = _detect_branch()
    base_url = f"https://raw.githubusercontent.com/atatotata/hachimi-tl-gemini-horses/{branch}/localized_data"
    zip_url = f"https://codeload.github.com/atatotata/hachimi-tl-gemini-horses/zip/refs/heads/{branch}"
    zip_dir = f"hachimi-tl-gemini-horses-{branch}/localized_data"
    if index_file.exists():
        try:
            with open(index_file, "r", encoding="utf-8") as f:
                old_idx = json.load(f)
                base_url = old_idx.get("base_url", base_url)
                zip_url = old_idx.get("zip_url", zip_url)
                zip_dir = old_idx.get("zip_dir", zip_dir)
        except Exception:
            pass
    # Always auto-correct URLs to match current branch
    base_url = f"https://raw.githubusercontent.com/atatotata/hachimi-tl-gemini-horses/{branch}/localized_data"
    zip_url = f"https://codeload.github.com/atatotata/hachimi-tl-gemini-horses/zip/refs/heads/{branch}"
    zip_dir = f"hachimi-tl-gemini-horses-{branch}/localized_data"

    # Font bundles: required by config.json (extra_asset_bundle -> replacement font).
    # Only these two non-JSON files are indexed; all other media stays out,
    # unless a `.full_media` sentinel exists in the repo root listing extra
    # allowed dirs (one per line). Sprite atlases broke stat numbers and
    # movies are huge: never indexed anywhere.
    FONT_BUNDLES = {"includes_win", "includes_android"}
    media_dirs = _load_media_dirs(index_file.parent)
    NEVER_INDEX_DIRS = _never_dirs(media_dirs)

    def _allowed(rel_path: str, fname: str) -> bool:
        if fname.endswith(".json") or fname in FONT_BUNDLES:
            return True
        return _media_allowed(rel_path, media_dirs)

    file_entries = []
    for root, dirs, files in os.walk(dest_tl):
        dirs[:] = [d for d in dirs if d not in NEVER_INDEX_DIRS]
        for file in files:
            if ".bak" in file:
                continue
            rel_path = (pathlib.Path(root) / file).relative_to(dest_tl).as_posix()
            if not _allowed(rel_path, file):
                continue
            fpath = pathlib.Path(root) / file
            rel_path = fpath.relative_to(dest_tl).as_posix()
            data = fpath.read_bytes()
            file_entries.append({
                "path": rel_path,
                "hash": hash_file(data),
                "size": len(data)
            })

    file_entries.sort(key=lambda x: x["path"])

    manifest = {
        "base_url": base_url,
        "zip_url": zip_url,
        "zip_dir": zip_dir,
        "files": file_entries
    }

    # newline="\n": hashes must match LF-normalized blobs or Hachimi
    # rejects downloads with "File hash mismatch" (Windows writes CRLF).
    with open(index_file, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    return len(file_entries)

def parse_upstream_files(raw_files) -> dict[str, str]:
    """Normalizes upstream files list-or-dict to {path: hash}."""
    res = {}
    if isinstance(raw_files, list):
        for item in raw_files:
            if isinstance(item, dict) and "path" in item and "hash" in item:
                res[item["path"]] = item["hash"]
    elif isinstance(raw_files, dict):
        for k, v in raw_files.items():
            if isinstance(v, dict) and "hash" in v:
                res[k] = v["hash"]
            else:
                res[k] = str(v)
    return res

def main():
    parser = argparse.ArgumentParser(description="Sync and overlay UmaTL upstream translations onto hachimi-tl-gemini-horses.")
    parser.add_argument("--upstream-url", default=DEFAULT_UPSTREAM_INDEX, help="URL to upstream index.json")
    parser.add_argument("--force", action="store_true", help="Force check and download of all files regardless of cache")
    parser.add_argument("--dry-run", action="store_true", help="Report potential changes without writing to disk")
    parser.add_argument("--regen-index", action="store_true",
                        help="Rebuild index.json from disk only (no network) and exit")
    parser.add_argument("--no-global-guard", action="store_true",
                        help="Disable the Global-first guard (Flagship branches only)")
    args = parser.parse_args()

    repo_root = pathlib.Path(__file__).parent.resolve()
    dest_tl = repo_root / "localized_data"
    index_file = repo_root / "index.json"
    cache_path = repo_root / CACHE_FILE

    if not args.dry_run:
        removed = prune_excluded_localize(dest_tl)
        if removed:
            print(f"Removed {removed} Error-102 keys from localize_dict.json")
        assert_no_excluded_localize(dest_tl)

    if args.regen_index:
        n = update_index_manifest(dest_tl, index_file)
        print(f"Updated index.json: {n} files indexed (BLAKE3 format).")
        return

    branch = _current_branch()
    protect_global = branch in GLOBAL_FIRST_BRANCHES and not args.no_global_guard
    global_text = load_global_text() if protect_global else {}
    global_cst = load_global_cst_keys() if protect_global else set()
    if protect_global:
        print(f"Global-first guard: ON (branch {branch}, "
              f"{len(global_text.get('47', {}))} cat47 names, "
              f"{len(global_cst):,} cst keys)", flush=True)
        if not global_text:
            print("  WARNING: Global master unavailable on this runner; "
                  "using preserve-existing fallback for Flagship dictionaries",
                  file=sys.stderr)

    print("=" * 60)
    print("UmaTL Upstream Synchronization & Overlay")
    print(f"Target repo root: {repo_root}")
    print(f"Upstream index:   {args.upstream_url}")
    print("=" * 60)

    # 1. Load upstream index
    try:
        print("Fetching upstream index.json...")
        raw_idx = fetch_url(args.upstream_url)
        upstream_index = json.loads(raw_idx.decode("utf-8"))
    except Exception as e:
        print(f"Error fetching upstream index: {e}", file=sys.stderr)
        sys.exit(1)

    upstream_base_url = upstream_index.get("base_url", "").rstrip("/")
    raw_files = upstream_index.get("files", [])
    upstream_file_map = parse_upstream_files(raw_files)
    print(f"Upstream reports {len(upstream_file_map)} files at {upstream_base_url}")

    # 2. Load cache
    cache = {}
    if not args.force and cache_path.exists():
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}

    # 3. Detect changes (skip media assets to keep repo lightweight and avoid
    # download timeouts; exception: font bundles UmaTL ships for the dialogue font,
    # plus `.full_media` allowlisted dirs — except atlas/movie paths, always)
    FONT_BUNDLES = {"includes_win", "includes_android"}
    media_dirs = _load_media_dirs(repo_root)
    NEVER_SYNC_PREFIXES = tuple(
        f"assets/{d}/" for d in _never_dirs(media_dirs))
    changed_files = []
    for rel_path, up_hash in upstream_file_map.items():
        if rel_path.startswith(NEVER_SYNC_PREFIXES):
            continue
        if not (rel_path.endswith(".json") or rel_path in FONT_BUNDLES
                or _media_allowed(rel_path, media_dirs)):
            continue
        if args.force or cache.get(rel_path) != up_hash:
            changed_files.append((rel_path, up_hash))

    if not changed_files:
        print("\nAll upstream files are already up-to-date with local overlay. No changes needed.")
        return

    print(f"\nDetected {len(changed_files)} upstream files with updates or new additions.")
    if args.dry_run:
        print("[Dry Run] Sample of files to be updated:")
        for rel_path, _ in changed_files[:20]:
            print(f"  - {rel_path}")
        if len(changed_files) > 20:
            print(f"  ... and {len(changed_files) - 20} more.")
        return

    # 4. Process files
    dict_stats = {}
    timelines_updated = 0
    other_assets_updated = 0
    errors = 0

    for i, (rel_path, up_hash) in enumerate(changed_files, 1):
        file_url = f"{upstream_base_url}/{rel_path}"
        target_path = dest_tl / rel_path

        try:
            content_bytes = fetch_url(file_url)
        except Exception as e:
            print(f"  [{i}/{len(changed_files)}] Failed to fetch {rel_path}: {e}")
            errors += 1
            continue

        target_path.parent.mkdir(parents=True, exist_ok=True)

        if rel_path in DICT_FILES:
            # Deep merge dictionary
            try:
                up_json = json.loads(content_bytes.decode("utf-8"))
                local_json = {}
                if target_path.exists():
                    with open(target_path, "r", encoding="utf-8") as f:
                        local_json = json.load(f)

                if rel_path == "text_data_dict.json":
                    upd, add = merge_text_data_dict(
                        local_json, up_json,
                        protect_global=protect_global,
                        global_text=global_text,
                        preserve_existing=protect_global and not global_text,
                    )
                elif rel_path == "character_system_text_dict.json":
                    upd, add = merge_cst_dict(
                        local_json, up_json,
                        protect_global=protect_global,
                        global_keys=global_cst,
                        preserve_existing=protect_global and not global_cst,
                    )
                else:
                    exclude = (
                        excluded_localize_keys()
                        if rel_path == "localize_dict.json"
                        else None
                    )
                    upd, add = merge_flat_dict(
                        local_json, up_json, exclude,
                        preserve_existing=protect_global,
                    )

                dict_stats[rel_path] = (upd, add)
                pinned = apply_pinned_overrides(rel_path, local_json)
                if pinned:
                    print(f"  [{i}/{len(changed_files)}] Re-applied {pinned} pinned local override(s) for {rel_path}")
                with open(target_path, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(local_json, f, ensure_ascii=False, indent=2)

                print(f"  [{i}/{len(changed_files)}] Merged {rel_path}: {upd} updated, {add} added")
                if rel_path == "text_data_dict.json" and protect_global:
                    exact, norm, total = _cat47_matches(local_json, global_text)
                    print(f"  Global cat47: {exact}/{total} exact, {norm}/{total} normalized")
                    if total and norm < 1100:
                        print("  WARNING: cat47 Global coverage dropped below 1,100; "
                              "check the guard and the repo snapshot.", file=sys.stderr)
                cache[rel_path] = up_hash
            except Exception as e:
                print(f"  [{i}/{len(changed_files)}] Error merging dict {rel_path}: {e}")
                errors += 1
        else:
            # Directly overwrite asset / timeline with upstream curated version
            try:
                target_path.write_bytes(content_bytes)
                if "storytimeline_" in rel_path or "hometimeline_" in rel_path:
                    timelines_updated += 1
                else:
                    other_assets_updated += 1
                cache[rel_path] = up_hash
            except Exception as e:
                print(f"  [{i}/{len(changed_files)}] Error writing {rel_path}: {e}")
                errors += 1

        if i % 100 == 0 or i == len(changed_files):
            print(f"  Progress: {i}/{len(changed_files)} files processed...")

    # 5. Save updated cache
    with open(cache_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cache, f, indent=2)

    # 5b. Enforce canonical horse-name spellings (MT-era misspellings
    # must not creep back in via upstream merges)
    fixed_names = apply_canonical_names(dest_tl)
    if fixed_names:
        print(f"  Canonical names enforced: {fixed_names} replacements")

    assert_no_excluded_localize(dest_tl)

    # 6. Rebuild index.json manifest
    print("\nRegenerating index.json manifest...")
    total_indexed = update_index_manifest(dest_tl, index_file)

    print("\n" + "=" * 60)
    print("Sync Summary:")
    for dname, (upd, add) in dict_stats.items():
        print(f"  - {dname}: {upd} keys replaced, {add} new keys added")
    print(f"  - Timelines updated: {timelines_updated}")
    print(f"  - Other assets (textures, etc.) updated: {other_assets_updated}")
    print(f"  - Total files currently in index.json: {total_indexed}")
    if errors:
        print(f"  - Warnings/Errors: {errors}")
    print("=" * 60)

if __name__ == "__main__":
    main()
