# GTNH Client Extras

A [packwiz](https://packwiz.infra.link/) pack of client-side extras for **GT New Horizons 2.9.3**:
mods, resource packs, a shader, and the gameplay configs used by my server. It's layered on top of
a normal GTNH instance. Prism Launcher syncs it on every launch, and GitHub opens a PR when anything has an update.

This repo only stores **links and checksums** to official downloads (Modrinth / GitHub releases),
never the files themselves.

## What's in it

| Type | Entry | Source | Updates |
|:--|:--|:--|:--|
| Mod | Better Foliage Legacy Edition | Modrinth | auto |
| Mod | Dynamic Surroundings (unofficial 1.7.10) | Modrinth | auto |
| Mod | MAtmos | Modrinth | auto |
| Mod | Sound Physics (mixin edition) | Modrinth | auto |
| Mod | ChromaPatch | GitHub `Summxx/ChromaPatch` | auto |
| Mod | Distant Horizons (GTNH, rple-biomes builds) | GitHub `GTNewHorizons/DistantHorizons` | auto |
| Mod | MouseSideButtonFix | GitHub `asdflj/MouseSideButtonFix` | auto |
| Mod | PlanNH + Offscreen | GitHub `GTNewHorizons/PlanNH`, `GTNewHorizons/Offscreen` | auto |
| Mod | MyCTMLib (for Modernity connected textures) | GitHub `ModernityGTNH/Modernity-GTNH` | **pinned** |
| Resource pack | Modernity GTNH + Just Productive Bees addon | GitHub `ModernityGTNH/Modernity-GTNH` | auto |
| Resource pack | Shadow UI (Modernity) | Modrinth | auto |
| Resource pack | Quieter Chests (50%) | GitHub `SkilledAlpaca/gtnh-quieter-chests` | auto |
| Shader | Complementary Reimagined | Modrinth | auto |
| Configs | `config/…`, `serverutilities/…` (GTNH Tweaks settings) | this repo | — |

**Not included, on purpose:**
- **TaskNH and JourneyMap** already ship with GTNH. TaskNH must match the server's version, and a
  second JourneyMap jar would conflict.
- **Files with no official download:** AE2 Dark Mode, BetterClick, the Kura packs, mat_zen and Eclipse-Shader.
  Keep those in the instance by hand. The pack never touches files it doesn't manage.
- **MyCTMLib is pinned.** Modernity ships a different jar for each GTNH version without saying which is which,
  so it stays on 1.4.4, which works with 2.9.3.

The configs are the same files as the server's `server-config/` folder (private repo). When you change one, change both.

## Set up Prism Launcher (once per instance)

1. Download `packwiz-installer-bootstrap.jar` from
   [packwiz-installer-bootstrap releases](https://github.com/packwiz/packwiz-installer-bootstrap/releases)
   and put it in the instance's `.minecraft` folder.
2. Edit the instance, then go to **Settings → Custom commands** and tick the box. Set **Pre-launch command** to:

   ```
   "$INST_JAVA" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/trannchris/gtnh-client-pack/main/pack.toml
   ```

3. Launch. A small window downloads anything new or changed before the game starts.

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
