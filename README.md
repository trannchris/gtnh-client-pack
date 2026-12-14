# GTNH Client Extras

A [packwiz](https://packwiz.infra.link/) pack of **custom** client-side files for **GT New Horizons 2.9.3**:
mods, resource packs and shaders that aren't part of GTNH itself. It's layered on top of a normal
GTNH instance. Prism Launcher syncs it on every launch, and GitHub opens a PR when anything has an update.
Files that GTNH ships are never replaced. Your config tweaks are applied as single-line overrides (see below).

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
| Mod | MyCTMLib (Modernity connected textures) | GitHub release `ModernityGTNH/Modernity-GTNH`, highest `29x` build | auto |
| Mod | Distant Horizons (GTNH, rple-biomes builds), **client + server** | GitHub release `GTNewHorizons/DistantHorizons` | auto |
| Mod | MouseSideButtonFix | GitHub release `asdflj/MouseSideButtonFix` | auto |
| Mod | PlanNH + Offscreen | GitHub releases `GTNewHorizons/PlanNH`, `GTNewHorizons/Offscreen` | auto |
| Resource pack | Modernity GTNH 29x + Just Productive Bees addon | GitHub release `ModernityGTNH/Modernity-GTNH` | auto |
| Resource pack | Kura Neon, Neon Extras, Reflections, Better Coils | GitHub repo files `KuramA-777/GTNH-2.9.X-Shader-Edits-and-PBR-Packs` | auto |
| Resource pack | Shadow UI (Modernity) | Modrinth | auto |
| Resource pack | Quieter Chests (50%) | GitHub release `SkilledAlpaca/gtnh-quieter-chests` | auto |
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

## Set up Prism Launcher (once per instance)

1. Put these two files in the instance's `.minecraft` folder:
   - `packwiz-installer-bootstrap.jar` from
     [packwiz-installer-bootstrap releases](https://github.com/packwiz/packwiz-installer-bootstrap/releases)
   - [`prelaunch.cmd`](prelaunch.cmd) from this repo
2. Edit the instance, then go to **Settings → Custom commands** and tick the box. Set **Pre-launch command** to:

   ```
   cmd /c prelaunch.cmd
   ```

3. Launch. A small window downloads anything new or changed, the config overrides are applied, and then the game starts.

## Updating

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
