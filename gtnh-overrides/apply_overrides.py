#!/usr/bin/env python3
"""Apply config-overrides.txt on top of the current config files.

Only the keys listed are changed. Every other line, including anything a new GTNH
version adds or changes, is left as GTNH ships it. It's safe to run on every start.

    apply_overrides.py [OVERRIDES_FILE] [GAME_DIR] [--side server|client]

Defaults (for the server's PRE_START_SCRIPT, which passes no arguments):
    OVERRIDES_FILE = $OVERRIDES_FILE or /overrides/config-overrides.txt
    GAME_DIR       = current directory (/data on the server)
    side           = $OVERRIDES_SIDE or "server"

Overrides file format:

    [config/GregTech/Pollution.cfg]
    Activate Pollution = false                 # key name, without the B:/I:/S: prefix
    world/chunk_claiming = true                # category/key when the key name isn't unique
    auto_shutdown/times = <04:00, 16:00>       # list values go in < >

    [config/lwjgl3ify.cfg] client              # only applied with --side client
    borderless = true

    [serverutilities/server/ranks.txt]
    */serverutilities.homes.max = 10           # every rank ([player], [vip], [admin])
    player/serverutilities.homes.max = 3       # one rank

    [options.txt] client                       # Minecraft options (key:value), also optionsnf.txt etc.
    resourcePacks = ["Modernity-29x-*.zip", "AE2-Dark-Mode.v.*.zip"]   # bottom → top, wildcards allowed

    [config/shaders.properties] client         # key=value files
    shaderPack = Eclipse-Shader KuraEdit*.zip

    [config/DistantHorizons.toml] server       # section/key, the value written as in the file
    common.multiThreading/numberOfThreads = 2

Pack names may use * and ?. They're matched against resourcepacks/ or shaderpacks/, so a pack keeps
its place after an update renames its file. A pattern with no matching file is left out with a warning.

Missing keys in .cfg and .toml files are reported and skipped. A renamed or removed key never gets
written back by accident. Missing keys in ranks.txt, options.txt and .properties files are added. This script never fails, so it never blocks the server from starting.
"""
import fnmatch
import json
import os
import re
import sys

warnings = 0


def log(msg):
    print(f"[config-overrides] {msg}", flush=True)


def warn(msg):
    global warnings
    warnings += 1
    log(f"WARNING: {msg}")


# ── overrides file ───────────────────────────────────────────────────────────
def parse_overrides(path, side):
    """-> {relative file path: [(category path list, key, value, line no)]}"""
    result, current, skip = {}, None, False
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            line = re.sub(r"\s+#.*$", "", raw).strip()
            if not line or line.startswith("#"):
                continue
            m = re.fullmatch(r"\[(.+?)\]\s*(server|client)?", line)
            if m:
                current = m.group(1).strip()
                skip = bool(m.group(2)) and m.group(2) != side
                if not skip:
                    result.setdefault(current, [])
                continue
            if current is None:
                warn(f"{path}:{n}: setting outside a [file] section: {raw.strip()}")
                continue
            if skip:
                continue
            if "=" not in line:
                warn(f"{path}:{n}: expected 'key = value': {raw.strip()}")
                continue
            lhs, value = (s.strip() for s in line.split("=", 1))
            *cats, key = lhs.split("/")
            result[current].append(([c.strip() for c in cats], key.strip(), value, n))
    return result


# ── Forge .cfg ───────────────────────────────────────────────────────────────
CFG_KEY = re.compile(r'^(\s*)([A-Z]):("?)(.+?)\3=(.*?)(\r?)$')
CFG_LIST = re.compile(r'^(\s*)([A-Z]):("?)(.+?)\3\s*<\s*(\r?)$')
CFG_OPEN = re.compile(r'^\s*("?)(.+?)\1\s*\{\s*\r?$')
CFG_CLOSE = re.compile(r"^\s*\}\s*\r?$")


def index_cfg(lines):
    """-> list of (category stack, key, line index, kind['value'|'list'], list end index)"""
    entries, stack, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("#"):
            i += 1
            continue
        if m := CFG_LIST.match(line):
            end = i + 1
            while end < len(lines) and lines[end].strip() != ">":
                end += 1
            entries.append((list(stack), m.group(4), i, "list", end))
            i = end + 1
            continue
        if m := CFG_KEY.match(line):
            entries.append((list(stack), m.group(4), i, "value", i))
        elif m := CFG_OPEN.match(line):
            stack.append(m.group(2))
        elif CFG_CLOSE.match(line) and stack:
            stack.pop()
        i += 1
    return entries


def apply_cfg(lines, overrides, rel):
    changed = 0
    for cats, key, value, n in overrides:
        matches = [e for e in index_cfg(lines)
                   if e[1] == key and (not cats or e[0][-len(cats):] == cats)]
        where = "/".join(cats + [key])
        if not matches:
            warn(f"{rel}: '{where}' not found (renamed or removed in this GTNH version?). Skipped.")
            continue
        if len(matches) > 1:
            options = ", ".join("/".join(e[0] + [key]) for e in matches)
            warn(f"{rel}: '{where}' is ambiguous, use one of: {options}. Skipped.")
            continue
        _, _, i, kind, end = matches[0]
        eol = "\r\n" if lines[i].endswith("\r\n") else "\n"
        if kind == "value":
            m = CFG_KEY.match(lines[i].rstrip("\n"))
            if value.startswith("<"):
                warn(f"{rel}: '{where}' is a single value, not a list. Skipped.")
                continue
            new = f"{m.group(1)}{m.group(2)}:{m.group(3)}{m.group(4)}{m.group(3)}={value}{eol}"
            if lines[i] != new:
                lines[i] = new
                changed += 1
        else:
            if not (value.startswith("<") and value.endswith(">")):
                warn(f"{rel}: '{where}' is a list: write it as <a, b, c>. Skipped.")
                continue
            indent = re.match(r"\s*", lines[i]).group(0) + "    "
            close_indent = re.match(r"\s*", lines[i]).group(0)
            items = [v.strip() for v in value[1:-1].split(",") if v.strip()]
            new_block = [f"{indent}{v}{eol}" for v in items] + [f"{close_indent} >{eol}"]
            if lines[i + 1:end + 1] != new_block:
                lines[i + 1:end + 1] = new_block
                changed += 1
    return changed


# ── ServerUtilities ranks.txt ────────────────────────────────────────────────
def apply_ranks(lines, overrides, rel):
    changed = 0
    for cats, key, value, n in overrides:
        rank = cats[0] if cats else "*"
        # current sections: name -> (header index, end index exclusive)
        headers = [(i, l.strip()[1:-1]) for i, l in enumerate(lines) if re.fullmatch(r"\[.+\]", l.strip())]
        targets = [h for h in headers if rank == "*" or h[1] == rank]
        if not targets:
            warn(f"{rel}: rank [{rank}] not found. Skipped.")
            continue
        for hi, name in reversed(targets):  # reversed: inserting lines keeps earlier indexes valid
            nxt = [h[0] for h in headers if h[0] > hi]
            end = nxt[0] if nxt else len(lines)
            eol = "\r\n" if lines[hi].endswith("\r\n") else "\n"
            found = False
            for i in range(hi + 1, end):
                if re.match(rf"^\s*{re.escape(key)}\s*:", lines[i]):
                    found = True
                    new = f"{key}: {value}{eol}"
                    if lines[i].rstrip("\r\n") != new.rstrip("\r\n"):
                        lines[i] = new
                        changed += 1
            if not found:
                insert_at = end
                while insert_at > hi + 1 and not lines[insert_at - 1].strip():
                    insert_at -= 1  # before the blank line(s) that separate ranks
                if insert_at > 0 and not lines[insert_at - 1].endswith(("\n", "\r\n")):
                    lines[insert_at - 1] += eol
                lines.insert(insert_at, f"{key}: {value}{eol}")
                changed += 1
    return changed


# ── key:value (options.txt) and key=value (.properties) ──────────────────────
PACK_FOLDERS = {"resourcePacks": "resourcepacks", "incompatibleResourcePacks": "resourcepacks",
                "shaderPack": "shaderpacks"}


def natural_key(name):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def resolve_pack(pattern, folder, rel, key):
    """'AE2-Dark-Mode.v.*.zip' -> newest matching file name in folder (None if no match)."""
    if not any(c in pattern for c in "*?"):
        if not os.path.exists(os.path.join(folder, pattern)):
            warn(f"{rel}: {key}: '{pattern}' isn't in {os.path.basename(folder)}/ (yet).")
        return pattern
    names = os.listdir(folder) if os.path.isdir(folder) else []
    matches = sorted((n for n in names if fnmatch.fnmatchcase(n, pattern) and not n.endswith(".txt")), key=natural_key)
    if not matches:
        warn(f"{rel}: {key}: nothing in {os.path.basename(folder)}/ matches '{pattern}', left out.")
        return None
    return matches[-1]


def apply_kv(lines, overrides, rel, sep, game_dir):
    changed = 0
    for cats, key, value, n in overrides:
        folder = os.path.join(game_dir, PACK_FOLDERS[key]) if key in PACK_FOLDERS else None
        if value.startswith("["):  # list of strings, written the way Minecraft does: ["a","b"]
            try:
                items = json.loads(value)
            except ValueError:
                warn(f"{rel}: {key}: write the list as [\"a\", \"b\"]. Skipped.")
                continue
            if folder:
                items = [r for r in (resolve_pack(i, folder, rel, key) for i in items) if r]
            value = json.dumps(items, separators=(",", ":"), ensure_ascii=False)
        elif folder:
            value = resolve_pack(value, folder, rel, key) or ""
            if not value:
                continue
        eol = "\r\n" if lines and lines[0].endswith("\r\n") else "\n"
        new = f"{key}{sep}{value}{eol}"
        for i, line in enumerate(lines):
            if line.split(sep, 1)[0] == key and not line.startswith("#"):
                if lines[i].rstrip("\r\n") != new.rstrip("\r\n"):
                    lines[i] = new
                    changed += 1
                break
        else:
            if lines and not lines[-1].endswith("\n"):
                lines[-1] += eol
            lines.append(new)
            changed += 1
    return changed


# ── .toml (single-line values) ───────────────────────────────────────────────
def apply_toml(lines, overrides, rel):
    changed = 0
    for cats, key, value, n in overrides:
        section, matches = "", []
        for i, line in enumerate(lines):
            if m := re.match(r"^\s*\[([^\[\]]+)\]\s*$", line):
                section = m.group(1).strip()
            elif (m := re.match(r"^(\s*)([\w.-]+)\s*=", line)) and m.group(2) == key \
                    and (not cats or section == "/".join(cats)):
                matches.append((i, m.group(1)))
        where = "/".join(cats + [key])
        if len(matches) != 1:
            why = "is ambiguous, add its section" if matches else "not found (renamed or removed in this version?)"
            warn(f"{rel}: '{where}' {why}. Skipped.")
            continue
        i, indent = matches[0]
        eol = "\r\n" if lines[i].endswith("\r\n") else "\n"
        new = f"{indent}{key} = {value}{eol}"
        if lines[i] != new:
            lines[i] = new
            changed += 1
    return changed


def apply_file(lines, overrides, rel, game_dir):
    name = os.path.basename(rel)
    if name.endswith(".toml"):
        return apply_toml(lines, overrides, rel)
    if name == "ranks.txt":
        return apply_ranks(lines, overrides, rel)
    if name.endswith(".properties"):
        return apply_kv(lines, overrides, rel, "=", game_dir)
    if name.endswith(".txt"):
        return apply_kv(lines, overrides, rel, ":", game_dir)
    return apply_cfg(lines, overrides, rel)


# ── main ─────────────────────────────────────────────────────────────────────
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--side")]
    side = os.environ.get("OVERRIDES_SIDE", "server")
    for a in sys.argv[1:]:
        if a.startswith("--side="):
            side = a.split("=", 1)[1]
    if "--side" in sys.argv[1:]:
        i = sys.argv.index("--side")
        side = sys.argv[i + 1]
        args = [a for a in args if a != side]
    overrides_path = args[0] if args else os.environ.get("OVERRIDES_FILE", "/overrides/config-overrides.txt")
    game_dir = args[1] if len(args) > 1 else os.getcwd()

    if not os.path.isfile(overrides_path):
        log(f"no overrides file at {overrides_path}, nothing to do")
        return
    total = 0
    for rel, overrides in parse_overrides(overrides_path, side).items():
        path = os.path.join(game_dir, rel)
        if not os.path.isfile(path):
            warn(f"{rel}: file doesn't exist yet (a mod creates it on first start), applied next start. Skipped.")
            continue
        with open(path, encoding="utf-8", newline="") as f:
            lines = f.read().splitlines(keepends=True)
        changed = apply_file(lines, overrides, rel, game_dir)
        if changed:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write("".join(lines))
            log(f"{rel}: {changed} setting(s) updated")
        total += changed
    log(f"done ({side}): {total} change(s), {warnings} warning(s)")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # never block the server / game from starting
        log(f"ERROR: {e!r}, configs left unchanged where not yet written")
    sys.exit(0)
