# GTNH Client Extras

A [packwiz](https://packwiz.infra.link/) pack of **custom** files for **GT New Horizons 2.9.3**:
mods, resource packs and shaders that aren't part of GTNH itself. It's layered on top of a normal
GTNH instance. Prism Launcher syncs it on every launch, and GitHub opens a PR when anything has an update.
Files that GTNH ships are never replaced. Your config tweaks are applied as single-line overrides (see below).

The [server repo](https://github.com/trannchris/gtnh-server-and-discord-manager) (private) uses this pack too, for
Distant Horizons and the config tweaks.

This repo only stores **links and checksums** to official downloads (Modrinth / GitHub),
never the files themselves.

## What's in it

| Type | Entry | Source | Updates |
|:--|:--|:--|:--|
| Mod | Better Foliage Legacy Edition | Modrinth | auto |
| Mod | Dynamic Surroundings (unofficial 1.7.10) | Modrinth | auto |
| Mod | MAtmos | Modrinth | auto |
| Mod | Sound Physics (mixin edition) | Modrinth | auto |
| Mod | ChromaPatch | GitHub release `Summxx/ChromaPatch` | auto |
| Mod | Photonics NH (alpha) | GitHub pre-release `Summxx/PhotonicsNH` | auto |
| Mod | MyCTMLib (Modernity connected textures) | GitHub release `ModernityGTNH/Modernity-GTNH`, highest `29x` build from `weekly-29x` releases | auto |
| Mod | Distant Horizons (GTNH, rple-biomes builds), **client + server** | GitHub release `GTNewHorizons/DistantHorizons` | auto |
| Mod | MouseSideButtonFix | GitHub release `asdflj/MouseSideButtonFix` | auto |
| Mod | PlanNH + Offscreen | GitHub releases `GTNewHorizons/PlanNH`, `GTNewHorizons/Offscreen` | auto |
| Resource pack | Modernity GTNH 29x + Just Productive Bees addon | GitHub release `ModernityGTNH/Modernity-GTNH`, `weekly-29x` releases only | auto |
| Resource pack | Kura Neon, Neon Extras, Reflections, Better Coils | GitHub repo files `KuramA-777/GTNH-2.9.X-Shader-Edits-and-PBR-Packs` | auto |
| Resource pack | Shadow UI (Modernity) | Modrinth | auto |
| Resource pack | Quieter Chests (50%) | GitHub release `SkilledAlpaca/gtnh-quieter-chests` | auto |
| Resource pack | JTweaks (Modernity add-on, sits above Modernity) | GitHub release `june-dev-username/JTweaks` | auto |
| Resource pack | AE2 Dark Mode | GitHub release `Ranzuu/AE2-Dark-Mode` | auto |
| Resource pack | BetterClick | GitHub release `DylanTaylor1/GTNH-ResourcePack` (`Stable`) | auto |
| Resource pack | MAtmos 2020 Zen (`mat_zen`, `35-` builds) | GitHub release `makamys/MAtmos-2020-Zen` | auto |
| Shader | Photon v1.4 (patched by ChromaPatch into *Photon [OBS07-Chroma Patch]*) | Modrinth | **pinned**: ChromaPatch only patches v1.4 |
| Shader | Eclipse (patched by ChromaPatch into *Eclipse-Shader KuraEdit [OBS07-Chroma Patch]*) | GitHub `Merlin1809/Eclipse-Shader`, `Unstable` branch | auto |

The Photon NH setup follows [ChromaPatch's instructions](https://github.com/Summxx/ChromaPatch#photonics-nh-alpha):
ChromaPatch, Photonics NH, the official `photon_v1.4.zip`, Eclipse and KuramA's packs. ChromaPatch writes the patched
shader packs into `shaderpacks/` at startup.

**Before merging an update PR:**
- An **Eclipse** update may need a newer ChromaPatch. ChromaPatch 1.1.0 targets commit `e89e6c6`.
- **Photonics NH** is an alpha.

**Not managed:**
- **Part of GTNH 2.9.3:** TaskNH, JourneyMap, Angelica, and GTNH's own resource packs.

## Server mods

The server installs this pack with `-s server`, so it only gets files marked `side = "both"` (currently
**Distant Horizons**, which needs to be on the server to send LODs to clients). Everything else is `side = "client"`.
To put another mod on both sides, change its `side` to `"both"`.

## Config tweaks

[`gtnh-overrides/config-overrides.txt`](gtnh-overrides/config-overrides.txt) lists **only the config lines you changed**
(pollution off, ServerUtilities homes/claims, borderless window, and others). After each sync,
`apply_overrides.py` sets just those keys in the instance's current config files. Everything else stays as
your GTNH version ships it, so a GTNH update never undoes a tweak and a tweak never undoes a GTNH change.
If GTNH renames or removes a key, it's reported as a `WARNING` and skipped.

This is the **only copy**: the server downloads it from this repo on every start too. Sections marked `client` only apply on the PC.
Needs Python 3 (`py` or `python`) on the PC.

**What's changed from GTNH's defaults** (details in the file):

| Change | Setting |
|:--|:--|
| Less annoying | Pollution off, no underground dirt or gravel, no butterflies, no red blood moon light, Game of Light and Sudoku never generate |
| Travel and building | Travel anchors 2048 blocks with 0.5 s cooldown, elevators through any blocks with range 40, fast structure auto-place, FindIt radius 64 |
| ServerUtilities | Ranks, chunk claiming (2000 claimed, 2000 loaded), `/home` `/back` `/spawn` `/tpa` `/warp`, 1% sleep, auto-shutdown at 04:00 and 16:00, named backups never auto-deleted |
| New worlds | Biomes 1.7x larger in `RWG2_CONTINENTS` worlds, which GTNH selects by default. Don't change it on an existing world |
| Server only | Distant Horizons limited to 2 threads |
| Client only | Borderless window, resource pack order, shader, Distant Horizons view distance 128 chunks with 4 threads and its SSAO off |

## Resource pack order and shader

The same file also keeps your **resource pack order** (`options.txt`) and **shader** (`config/shaders.properties`).
They're set on every launch, so a new instance or a pack update never loses them:

```
[options.txt] client
resourcePacks = ["BetterClick.zip", ..., "Modernity-29x-*.zip", "Jtweaks*.zip", ..., "KuraNeonGTNH-V*.zip"]

[config/shaders.properties] client
enableShaders = true
shaderPack = Eclipse-Shader KuraEdit*.zip
```

- **Order is bottom → top:** the last entry is the top of the in-game list and wins conflicts.
- **`*` matches version numbers,** so when an update renames a pack (`AE2-Dark-Mode.v.1.25.zip` → `v.1.26.zip`), it stays
  enabled and in the same place. Minecraft alone would silently turn a renamed pack off.
- **Changes made in-game last until the next launch.** To keep a new order or shader, edit these lines (or ask Claude to copy them
  from your `options.txt`), then commit and push.
- **To switch to Photon:** `shaderPack = Photon*OBS07*.zip`.
- Other settings (keybinds, video, sounds) aren't touched. They stay in the instance; copy them to a new one (see below).

## Set up Prism Launcher from scratch

Use this for a brand-new PC or a fresh instance. Needs Prism Launcher, a Java 25 JDK (e.g. Temurin) and Python 3.

1. **Create the GTNH instance.** Download the GTNH **client** for the same version as the server from
   [gtnewhorizons.com](https://www.gtnewhorizons.com/downloads/) (the Java 17+ / MultiMC-Prism zip).
   In Prism, go to **Add Instance → Import** and pick the zip.
2. **Java and memory:** edit the instance → **Settings → Java**. Select the Java 25 install and set memory
   (GTNH recommends 6–8 GB or more with shaders and Distant Horizons).
3. **Add the sync files** to the instance's `.minecraft` folder (Prism: right-click the instance → **Folder**):
   - `packwiz-installer-bootstrap.jar` from
     [packwiz-installer-bootstrap releases](https://github.com/packwiz/packwiz-installer-bootstrap/releases)
   - [`prelaunch.cmd`](prelaunch.cmd) from this repo (use **Raw → Save as**)
4. **Pre-launch command:** edit the instance → **Settings → Custom commands**, tick the box, and set **Pre-launch command** to:

   ```
   cmd /c prelaunch.cmd
   ```

5. **Launch.** A window downloads every file in this pack, your config tweaks are applied, and the game starts.
   Your resource pack order and shader are applied too (see [Resource pack order and shader](#resource-pack-order-and-shader)).

## New GTNH version (new Prism instance)

Upgrade the **server first** (see the server repo's README), then the client. Both must be on the same version.
GTNH recommends a fresh instance instead of updating the old one in place:

1. **Run the [checklist](#new-gtnh-version-checklist) below** and fix anything it flags in this repo first.
2. Do steps 1–4 of [Set up Prism Launcher from scratch](#set-up-prism-launcher-from-scratch) with the new client zip.
3. **Copy your personal files** from the old instance's `.minecraft` into the new one, where present:

   | Copy | Why |
   |:--|:--|
   | `options.txt`, `optionsnf.txt`, `knownkeys.txt` | Keybinds, video and sound settings (pack order and shader are re-applied anyway) |
   | `shaderpacks/*.txt` | Your per-shader settings (e.g. `Eclipse-Shader KuraEdit [OBS07-Chroma Patch].zip.txt`) |
   | `config/DistantHorizons.toml`, `config/angelica-options.json` | Distant Horizons and Angelica video settings |
   | `servers.dat` | Saved server list |
   | `journeymap/`, `visualprospecting/` | Maps, waypoints, found ore veins |
   | `saves/`, `screenshots/` | Single-player worlds, screenshots |
   | `packwiz.json` | Lets the sync know which files it already manages |

   **Don't copy** the rest of `config/`, or `mods/` and `serverutilities/`. The new version's configs must stay fresh, and your tweaks are
   re-applied on top of them automatically. The resource packs and shaders from this pack are downloaded again.
4. **Launch,** then check Prism's log (the **Minecraft log** tab) for lines starting with `[config-overrides] WARNING`.
   Each one means GTNH renamed or removed a setting you tweak. Fix it in
   [`gtnh-overrides/config-overrides.txt`](gtnh-overrides/config-overrides.txt), because the server uses the same file.
5. Keep the old instance until the new one works, then delete it.

## New GTNH version checklist

Custom mods are built for specific GTNH versions, and mods that GTNH ships (Angelica, lwjgl3ify, GTNHLib, UniMixins)
change with each release. Before upgrading, open GTNH's changelog for the new version, then check each row:

| Entry | What to check | Where | If it's not compatible |
|:--|:--|:--|:--|
| **Already in GTNH?** | Whether the new GTNH version now includes any mod in this pack (e.g. Distant Horizons, PlanNH, Offscreen). Two copies of a mod crash the game | GTNH changelog / mod list | Delete its `.pw.toml` and its `github-sources.toml` section, then refresh |
| **ChromaPatch** | Supports the new GTNH and Angelica version, and the Eclipse/Photon versions in this pack | [README](https://github.com/Summxx/ChromaPatch) and releases | Wait for a release; Photon and Eclipse won't look right without it |
| **Photonics NH** (alpha) | Supports the new Angelica version | [releases](https://github.com/Summxx/PhotonicsNH/releases) | Pin the last working build (`pinned = true` in `github-sources.toml`) or remove it |
| **Photon shader** | Stays **pinned to v1.4** because ChromaPatch only patches v1.4. Only change it when ChromaPatch's README names a newer Photon | [ChromaPatch README](https://github.com/Summxx/ChromaPatch#photonics-nh-alpha) | Leave it pinned |
| **Eclipse shader** | Which Eclipse commit the current ChromaPatch release targets (`e89e6c6` for ChromaPatch 1.1.0) | ChromaPatch release notes | Pin `shaderpacks/eclipse.pw.toml` (`pinned = true`) to that commit |
| **Distant Horizons** (also on the server) | Needs current lwjgl3ify, GTNHLib, UniMixins and Angelica. Check the newest release's notes | [releases](https://github.com/GTNewHorizons/DistantHorizons/releases) | Set `side = "client"` (server only) or remove it |
| **MyCTMLib + Modernity** | `29x` builds are for GTNH 2.9.x. A new major version may need a new build line | [Modernity-GTNH releases](https://github.com/ModernityGTNH/Modernity-GTNH/releases) | Change the `29[0-9]` / `29x` patterns in `github-sources.toml`, then run `pack.py update` |
| **Kura packs** | The source repo is for GTNH **2.9.X**. KuramA may start a new repo for the next version | [KuramA-777 on GitHub](https://github.com/KuramA-777?tab=repositories) | Point the four `kura-*` entries in `github-sources.toml` at the new repo |
| **AE2 Dark Mode, BetterClick, Shadow UI, Quieter Chests** | Resource packs: a mismatch only looks wrong, it can't crash. Check textures in-game | Their release pages | Disable the pack in-game until it's updated |
| **Better Foliage, Dynamic Surroundings, MAtmos (+ mat_zen), Sound Physics, MouseSideButtonFix** | Old 1.7.10 mods that rarely change. Make sure the game starts | Crash log | Remove the `.pw.toml` |
| **Config tweaks** | `[config-overrides] WARNING` lines after the first launch (client) and start (server) | Prism log / `podman compose logs mc` | Rename or delete the line in `config-overrides.txt` |

To remove an entry: delete its `.pw.toml` (and its section in `github-sources.toml`), then run `python tools/pack.py refresh`,
commit and push. The next launch deletes the file from the instance.

## Troubleshooting

- **`SocketTimeoutException: timeout` or `Failed to download ...: timeout` in the pre-launch window:** a download server
  (usually GitHub releases or Modrinth) was slow. Nothing is broken: launch again. Files that already downloaded aren't fetched
  again, and anything that failed keeps its previous version until the next launch.
- **`[config-overrides] WARNING ... nothing matches 'X*.zip', left out`:** that pack isn't downloaded yet (see above),
  or its file name changed so much that the pattern no longer fits. Fix the pattern in `config-overrides.txt`.

## Updating (weekly)

**The short version:** a PR shows up → read the list (and the [checklist](#new-gtnh-version-checklist) for Eclipse or Photonics NH) →
close and reopen it so checks run → **Squash and merge** → launch Prism. The server picks up `side = "both"` changes on its
next restart (`podman compose restart mc`). The full routine for both repos is in the server README's
**My Workflow (cheat sheet)**.


- **Automatic:** every Monday the *Update pack* workflow checks Modrinth (1.7.10 versions only) and
  the GitHub releases listed in `github-sources.toml`. If anything is newer, it opens a PR. Merge it,
  and the next launch installs it.
- **Manual:**
  1. Run `python tools/pack.py update` to bump entries, or edit a `.pw.toml` by hand.
  2. Run `python tools/pack.py refresh`, then commit and push.
- **Add a file from GitHub:** create a `.pw.toml` like the existing ones, add a section to `github-sources.toml`,
  then refresh.
- **Stop an entry from updating:** set `pinned = true` in `github-sources.toml`. For Modrinth entries, remove the
  `[update.modrinth]` section.

Pull requests are checked automatically: the index must be up to date and every download link must work.
