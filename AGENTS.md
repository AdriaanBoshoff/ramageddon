# RAMageddon: handoff

State as of 2026-12-23. Read this first, then `README.md` for commands, controls and the file map.

## What this is

A joke lane-defense game in the style of Plants vs. Zombies. Living PC parts protect the player's RAM from
millionaires who want to build data centers. It runs in the browser: Phaser 4.3, TypeScript 7.1, Vite 8.4.

The working title was GamersVsMillionaires. It survives as the tagline on the title screen and in the save key
(`gvm-save-v1` in `src/save.ts`). Changing that key would wipe players' progress.

## What the user asked for

- The look and feel of the original PvZ with modern graphics, but **no PvZ assets**. Everything is original.
- **No paid services.** Assets are generated locally with ComfyUI. The user allowed downloading what is needed for that.
- Boss fights that parody Jensen Huang and Sam Altman. They became "Jensen Wrong" and "Ram Altman", drawn as
  obvious cartoon spoofs. The image prompts describe the characters and don't name the real people.
- The servers listen on `0.0.0.0` so the user can play from another PC.

The user is a developer but new to game development, so explain game terms when they come up.

## State

Complete and playable: seven story levels, endless mode, eight defenders, five regular enemies plus parachutists,
two bosses, menu, level select, tutorial hints, pause, 2x speed, saved progress, art, music, sound and voice lines.

Checked on the date above:

- `npm test`: 15 of 15 pass. `npm run build` passes, including the type check.
- A bot played levels 1 to 7 in the real game scene without errors. It won 1 to 6 and lost 7.
- Real mouse and keyboard input was tried on level 1. The user has it working from a second PC.
- Bot win rates from `npm run balance 80`: levels 1 to 3 100%, level 4 99%, level 5 60%, level 6 81%, level 7 41%.
  Endless mode shows 0% because it cannot be won. The bot is a mediocre player, so use these numbers to compare changes.

Not checked:

- **Nobody has reported on the audio.** The agent that made it cannot hear. Some takes were ranked with software, but the
  final explosion, laser and crush sounds were not.
- Winning level 7 in the real scene (its win screen has no card to unlock), endless mode in the real scene,
  the unplug tool with a real click, and touch screens.
- Balance with human players. The user was invited to give feedback and has not yet.

## Things that are easy to get wrong

- The code is on GitHub in the private repository `AdriaanBoshoff/ramageddon`, branch `main`. Keep it private unless the user says otherwise.
- `art/raw` (101 MB) holds the source images and audio. It is in `.gitignore`, and `pack.py` and `pack_audio.sh` need it.
  Don't delete it: it exists only on the user's PC. Regenerating gives different images: most used seed 7, but the final `mouse` used seed 11.
- `src/sim` must not import Phaser. The tests and the balance bot run it directly in Node. That is also why imports there
  end in `.ts` and why the code avoids TypeScript syntax that Node cannot strip, such as enums and parameter properties.
- The rules advance in fixed steps of 1/60 s and report what happened as events. `GameScene.react()` turns those into
  visuals and sound. Put new rules in `sim.ts` and new effects in `game.ts`.
- Phaser 4 differs from most Phaser 3 examples online. Look things up in `node_modules/phaser/skills/`.
- Phaser reuses scene objects. Reset per-game state in `GameScene.init()`, not in the constructor.
- Pausing stops the simulation, but not Phaser tweens or `time.delayedCall`.
- Walking is cut-out animation: `pack.py` splits walkers into torso, front leg and back leg using `tools/rigs.json`, and
  `EnemyView` swings the legs. The hard-hat and vault enemies share the investor's legs and crop, so losing the armor
  doesn't make them jump.
- `src/art.json` is written by `pack.py`. Don't edit it by hand.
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
- `pack.py` and `sheet.py` need Pillow, which the system Python lacks. Run them with
  `D:\AI\ComfyUI_windows_portable\python_embeded\python.exe`. `gen_art.py` works with either Python.
- **Run one GPU job at a time.** The PC bluescreened (0x116, `nvlddmkm.sys`, insufficient resources) while ComfyUI had
  models loaded and two `listen.py` processes ran in parallel. That was the likely cause, though it isn't proven.
- After the crash, one image was corrupt. If the PC crashes again, check that the files in `public/assets` still open.

## Before any public release

- The images come from FLUX.2 klein 4B (Apache-2.0). Check the licenses for Stable Audio 3 and ACE-Step 1.5, mainly if money is involved.
- The bosses parody real people. That needs some thought before selling the game.

## Next step

Nothing is unfinished. The expected next task is tuning difficulty and sound from the user's playtesting.
Balance numbers are in `src/sim/data.ts`. Run `npm test` and `npm run balance` after changing them.
