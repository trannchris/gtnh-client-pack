#!/usr/bin/env python3
"""Maintain this packwiz pack without the packwiz CLI.

  python tools/pack.py refresh [--check]   rebuild index.toml + pack.toml hashes
  python tools/pack.py update              bump Modrinth / GitHub-release entries, then refresh

Metafiles (*.pw.toml) use the standard packwiz format, so packwiz-installer
(and the packwiz CLI, if you have it) read them normally.

Update sources:
  * Modrinth:  the metafile's [update.modrinth] section (project + version id)
  * GitHub:    github-sources.toml maps a metafile to a repo + asset regex.
               Entries with pinned = true are never updated.
"""
import hashlib
import json
import os
import re
import sys
import tomllib
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Never part of the pack (also listed in .packwizignore for the packwiz CLI)
IGNORE_DIRS = {".git", ".github", "tools"}
IGNORE_FILES = {"pack.toml", "index.toml", "github-sources.toml", "README.md",
                "LICENSE", "prelaunch.cmd", ".packwizignore", ".gitattributes", ".gitignore"}
UA = {"User-Agent": "gtnh-client-pack-updater"}
MC_VERSION = "1.7.10"


# ── helpers ──────────────────────────────────────────────────────────────────
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def q(s):
    """TOML basic string."""
    return json.dumps(s, ensure_ascii=False)


def http_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def github_headers():
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    h = {"Accept": "application/vnd.github+json"}
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def write_metafile(path, name, filename, side, url, hash_format, hash_, update=None):
    lines = [f"name = {q(name)}", f"filename = {q(filename)}", f"side = {q(side)}", "",
             "[download]", f"url = {q(url)}", f"hash-format = {q(hash_format)}", f"hash = {q(hash_)}"]
    if update:
        lines += ["", "[update]"]
        for provider, fields in update.items():
            lines.append(f"[update.{provider}]")
            lines += [f"{k} = {q(v)}" for k, v in fields.items()]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def load_toml(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


# ── refresh ──────────────────────────────────────────────────────────────────
def pack_files():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
        dirnames[:] = sorted(d for d in dirnames if not (rel_dir == "." and d in IGNORE_DIRS))
        for fn in sorted(filenames):
            rel = fn if rel_dir == "." else f"{rel_dir}/{fn}"
            if rel_dir == "." and fn in IGNORE_FILES:
                continue
            out.append(rel)
    return sorted(out)


def refresh(check=False):
    lines = ['hash-format = "sha256"']
    for rel in pack_files():
        lines += ["", "[[files]]", f"file = {q(rel)}", f"hash = {q(sha256_file(os.path.join(ROOT, rel)))}"]
        if rel.endswith(".pw.toml"):
            lines.append("metafile = true")
    index = "\n".join(lines) + "\n"
    index_hash = hashlib.sha256(index.encode()).hexdigest()

    pack_path = os.path.join(ROOT, "pack.toml")
    pack_text = open(pack_path, encoding="utf-8").read()
    new_pack = re.sub(r'(\[index\][^\[]*?hash = ")[0-9a-f]*(")', rf"\g<1>{index_hash}\g<2>", pack_text, flags=re.S)

    index_path = os.path.join(ROOT, "index.toml")
    old_index = open(index_path, encoding="utf-8").read() if os.path.exists(index_path) else ""
    if check:
        if old_index != index or new_pack != pack_text:
            sys.exit("index.toml / pack.toml are out of date: run `python tools/pack.py refresh`")
        print("index.toml and pack.toml are up to date")
        return
    with open(index_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(index)
    with open(pack_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_pack)
    print(f"refreshed index: {len(pack_files())} files")


# ── update: Modrinth ─────────────────────────────────────────────────────────
def modrinth_filters(folder):
    # Shaders aren't tagged with 1.7.10 on Modrinth; mods/resource packs are.
    if folder == "mods":
        return {"loaders": ["forge"], "game_versions": [MC_VERSION]}
    if folder == "resourcepacks":
        return {"game_versions": [MC_VERSION]}
    return {}


def update_modrinth(path, meta, changes):
    mr = meta["update"]["modrinth"]
    folder = os.path.basename(os.path.dirname(path))
    params = {k: json.dumps(v) for k, v in modrinth_filters(folder).items()}
    url = f"https://api.modrinth.com/v2/project/{mr['mod-id']}/version"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    versions = [v for v in http_json(url) if v["version_type"] == "release"]
    if not versions:
        return
    latest = max(versions, key=lambda v: v["date_published"])
    if latest["id"] == mr["version"]:
        return
    f = next((f for f in latest["files"] if f["primary"]), latest["files"][0])
    write_metafile(path, meta["name"], f["filename"], meta.get("side", "both"), f["url"], "sha512",
                   f["hashes"]["sha512"], {"modrinth": {"mod-id": mr["mod-id"], "version": latest["id"]}})
    changes.append(f"{meta['name']}: {meta['filename']} -> {f['filename']} (Modrinth)")


# ── update: GitHub ───────────────────────────────────────────────────────────
def version_key(name):
    """Natural sort: 'MyCTMLib-1.5.0-292.jar' > 'MyCTMLib-1.4.9-291.jar'."""
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", name)]


def sha256_url(url):
    h = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        for chunk in iter(lambda: r.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def latest_release_asset(src):
    """type = "release" (default): newest release, best-versioned matching asset."""
    tag_re = re.compile(src.get("tag", ".*"))
    asset_re = re.compile(src["asset"])
    releases = http_json(f"https://api.github.com/repos/{src['repo']}/releases?per_page=30", github_headers())
    candidates = []
    for r in releases:
        if r["draft"] or (r["prerelease"] and not src.get("prerelease")) or not tag_re.fullmatch(r["tag_name"]):
            continue
        assets = [a for a in r["assets"] if asset_re.fullmatch(a["name"])]
        if assets:
            candidates.append((r["published_at"], r, max(assets, key=lambda a: version_key(a["name"]))))
    if not candidates:
        return None
    _, release, asset = max(candidates, key=lambda c: c[0])
    digest = (asset.get("digest") or "").removeprefix("sha256:") or sha256_url(asset["browser_download_url"])
    return asset["name"], asset["browser_download_url"], digest, release["tag_name"]


def latest_repo_file(src):
    """type = "file": a file committed to the repo (newest version matching `path`)."""
    repo, gh = src["repo"], github_headers()
    commit = http_json(f"https://api.github.com/repos/{repo}/commits/HEAD", gh)["sha"]
    folder = src.get("folder", "")
    entries = http_json(f"https://api.github.com/repos/{repo}/contents/{folder}?ref={commit}", gh)
    path_re = re.compile(src["path"])
    files = [e for e in entries if e["type"] == "file" and path_re.fullmatch(e["name"])]
    if not files:
        return None
    best = max(files, key=lambda e: version_key(e["name"]))
    url = f"https://raw.githubusercontent.com/{repo}/{commit}/{urllib.parse.quote(best['path'])}"
    return best["name"], url, sha256_url(url), commit[:7]


def latest_branch_archive(src):
    """type = "branch": a ZIP of the branch's newest commit (GitHub "Download ZIP")."""
    repo = src["repo"]
    commit = http_json(f"https://api.github.com/repos/{repo}/commits/{src['branch']}", github_headers())["sha"]
    url = f"https://github.com/{repo}/archive/{commit}.zip"
    return None, url, sha256_url(url), commit[:7]


def update_github(rel, src, changes):
    path = os.path.join(ROOT, rel)
    meta = load_toml(path)
    if src.get("pinned"):
        return
    kind = src.get("type", "release")
    if kind == "branch" and src["branch"] and meta["download"]["url"].split("/")[-1].removesuffix(".zip") == \
            http_json(f"https://api.github.com/repos/{src['repo']}/commits/{src['branch']}", github_headers())["sha"]:
        return  # already on the branch's newest commit; skip the large download
    found = {"release": latest_release_asset, "file": latest_repo_file, "branch": latest_branch_archive}[kind](src)
    if not found:
        print(f"warning: nothing matching for {rel} in {src['repo']}")
        return
    filename, url, digest, version = found
    filename = filename or meta["filename"]  # branch ZIPs keep their configured file name
    # Same bytes (e.g. an addon re-uploaded unchanged each week): nothing to do
    if meta["download"].get("hash-format") == "sha256" and meta["download"]["hash"] == digest:
        return
    write_metafile(path, meta["name"], filename, meta.get("side", "both"), url, "sha256", digest)
    old = meta["filename"] if filename != meta["filename"] else f"{meta['filename']} (new build)"
    changes.append(f"{meta['name']}: {old} -> {filename} ({src['repo']} {version})")


def update():
    changes = []
    gh_sources = load_toml(os.path.join(ROOT, "github-sources.toml"))
    for rel in pack_files():
        if not rel.endswith(".pw.toml"):
            continue
        meta = load_toml(os.path.join(ROOT, rel))
        if "modrinth" in meta.get("update", {}):
            update_modrinth(os.path.join(ROOT, rel), meta, changes)
        elif rel in gh_sources:
            update_github(rel, gh_sources[rel], changes)
    refresh()
    summary = "\n".join(f"- {c}" for c in changes) or "No updates."
    print(summary)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={'true' if changes else 'false'}\n")
            f.write("summary<<EOF\n" + summary + "\nEOF\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "refresh":
        refresh(check="--check" in sys.argv)
    elif cmd == "update":
        update()
    else:
        sys.exit(__doc__)
