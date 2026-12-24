# RAMageddon: handoff

State as of 2026-12-24. Read this first, then `README.md` for commands, controls and the file map.

## What this is

A joke lane-defense game in the style of Plants vs. Zombies. Living PC parts protect the player's RAM from
millionaires who want to build data centers. It runs in the browser: Phaser 4.3, TypeScript 7.1, Vite 8.4.

The working title was GamersVsMillionaires. It survives as the tagline on the title screen and in the save key
(`gvm-save-v1` in `src/save.ts`). Changing that key would wipe players' progress.

## What the user asked for

- The look and feel of the original PvZ with modern graphics, but **no PvZ assets**. Everything is original.
- **All artwork is made by code** (Blender scripts in `tools/art`). The user rejected AI-generated images because parts didn't match. Don't bring them back.
- **No animal features on humans.** "Elon Tusk" has no tusks; only the name is the joke.
- **No paid services.** Audio is generated locally with ComfyUI.
- The map is a complete gamer bedroom with the rest of the house cut off, RAM must look like real desktop DIMMs, and roombas sleep in docking stations.
- Smooth animation and clearly visible states (damaged, attacking, slowed, charging, armed).
- Boss fights that parody AI and tech bosses: "Mark Zuckerborg" (level 4), "Jensen Wrong" (5), "Elon Tusk" (6) and "Ram Altman" (7).
  They are obvious cartoon spoofs, not likenesses.
- The servers listen on `0.0.0.0` so the user can play from another PC.

The user is a developer but new to game development, so explain game terms when they come up.

## State

Complete and playable: seven story levels, endless mode, eight defenders, five regular enemies plus parachutists, four bosses, menu, level select
with boss portraits, tutorial hints, pause, 2x speed, saved progress, sound and voice lines. All art was rebuilt in Blender code.

Checked on the date above:

- `npm test`: 27 of 27 pass. `npm run build` passes, including the type check.
- A bot played levels 1 to 7 in the real game scene without errors. After the upgrades and new models it played 1, 3, 5, 6, 7 and 25 endless waves
  with a fully upgraded lawn, again without errors.
- Every character, damage state and boss ability was looked at in screenshots, as were the win and lose screens.
- Bot win rates from `npm run balance 100`: levels 1 to 4 100%, 5 88%, 6 68%, 7 67%.
  That is after the user asked for shorter recharges: Chonk Sink 15 s, Blue Screen 12 s, Liquid Cooler 5 s. Endless shows 0% because it cannot be won.
  The bot is a mediocre player, so use these numbers to compare changes.

- Upgrades were bought with real clicks in the game: lawn, card, level cap, repair, and a wall holding a bulldozer.
- `npm run endless 16`: the typical game ends at wave 37 without upgrades and 62 with them. The user got stuck at wave 42 before upgrades existed.

Not checked:

- **Nobody has reported on the audio.** The agent that made it cannot hear. The new bosses reuse existing sounds.
- Smoothness on a real screen: the preview pane was throttled, so motion was checked frame by frame.
- How much easier upgrades make the story levels for a human. The balance bot rarely buys them.
- The unplug tool with a real click, touch screens, and balance with human players.

## Things that are easy to get wrong

- The code is on GitHub in `AdriaanBoshoff/ramageddon`, branch `main`. The user made it public on 2026-12-24, so never commit anything private.
- `art/raw` is not in git. The images there can be rendered again with `tools/art/render.py`, but **the source audio cannot be recreated identically** and
  `pack_audio.sh` needs it. Don't delete it.
- `src/sim` must not import Phaser. The tests and the balance bot run it directly in Node. That is also why imports there
  end in `.ts` and why the code avoids TypeScript syntax that Node cannot strip, such as enums and parameter properties.
- The rules advance in fixed steps of 1/60 s and report what happened as events. `GameScene.react()` turns those into
  visuals and sound. Put new rules in `sim.ts` and new effects in `game.ts`.
- Phaser 4 differs from most Phaser 3 examples online. Look things up in `node_modules/phaser/skills/`.
- Phaser reuses scene objects. Reset per-game state in `GameScene.init()`, not in the constructor.
- Every defender level is its own model (`tools/art/upgrades.py`) and sprite sheet, named `gpu`, `gpu2`, `gpu3`. `skinOf` in `views.ts` picks it.
  The user asked for new models, not resized ones.
- Upgrades are data: `upgrades` in `data.ts`, added up by `perks(id, level)`. A field that a level leaves out keeps its earlier value.
  The energy drink explodes at once, so its card has the level (`sim.energyLevel`), not the can.
- Endless enemies gain 3% health per wave after wave 30 (`TOUGHER_BY`). Without that, a fully upgraded lawn never loses.
  Compare enemy health with `e.maxHp`, not with `ENEMIES[id].hp`.
- The user found the opening too anxious, so it is calm on purpose: `minWait` in `sim.ts` keeps early waves about 24 s apart however fast
  the player kills, and new enemy types come later. A test guards this. Tune late difficulty with `growth`, not with the opening.
- The game is online at https://adriaanboshoff.github.io/ramageddon/. `npm run publish-game` tests, builds and replaces the `gh-pages` branch.
  Pushing to `main` does not update the site. The user wants one repository, not a separate one for the site.
- Pausing stops the simulation, but not Phaser tweens or `time.delayedCall`.
- Characters are sprite sheets. Animation names: `walk`, `eat`, `special`, `idle`, `act`; `_d` means damaged, `_w` wrecked (heatsink only).
  All sheets share one foot position per character, stored as `ox`/`oy` in `src/art.json`, so states can be swapped without jumps.
- `BOARD` in `views.ts` and the grid constants in `tools/art/house.py` must match, because the lawn squares are part of the map picture.
- Rendering uses the GPU. A new pose is one more entry in `SETS` in `render.py`.
- `src/art.json` is written by `tools/art/pack.py`. Don't edit it by hand.
- When repacking audio, pass the chosen takes: `bash tools/pack_audio.sh shoot=1 alarm=1`.
- A browser tab in the background slows down to a few frames per second. That is not a performance bug: the game ran
  at 144 fps in a visible tab.

## Servers

| Command | Port | Use |
| --- | --- | --- |
| `npm run dev` | 5199 | Live reload. Sends about 24 MB of unminified Phaser, so the first load over a network is slow. |
| `npm run preview` | 4173 | Serves `dist/`. Run `npm run build` first, and again after each change. |

Both ports are strict: a second copy fails instead of moving to another port. The Claude desktop app may still be running both.

## Making assets on this PC

- RTX 3060 with 12 GB of VRAM. ComfyUI is in `D:\AI\ComfyUI_windows_portable`, helper scripts in `D:\AI\tools`.
  ComfyUI was off when this was written. Start it with `comfy.py start` and stop it with `comfy.py stop`.
- `tools/art/pack.py` needs Pillow, which the system Python lacks. Use `D:\AI\ComfyUI_windows_portable\python_embeded\python.exe`.
- Blender: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- **Run one GPU job at a time.** The PC bluescreened (0x116, `nvlddmkm.sys`, insufficient resources) while ComfyUI had
  models loaded and two `listen.py` processes ran in parallel. That was the likely cause, though it isn't proven.
- After the crash, one image was corrupt. If the PC crashes again, check that the files in `public/assets` still open.

## Before any public release

- Licenses, looked up on 2026-12-24 from summaries, not the full texts: Stable Audio 3 allows free use of its output, also commercially, below
  $1M yearly revenue. ACE-Step 1.5 is listed as MIT. Read the originals before selling the game.
- The bosses parody real people. That needs some thought before selling the game.

## Next step

Nothing is unfinished. The expected next task is tuning difficulty, sound and looks from the user's playtesting.
Balance numbers are in `src/sim/data.ts`. Run `npm test` and `npm run balance` after changing them.
