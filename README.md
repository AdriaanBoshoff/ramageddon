# RAMageddon

Play it in the browser: https://adriaanboshoff.github.io/ramageddon/

A lane-defense joke game. Living PC parts protect your RAM from millionaires who want to build data centers.
Built with Phaser 4, TypeScript and Vite. No accounts, servers or paid services.

    npm install
    npm run dev        # http://localhost:5199, also reachable from other devices on your network
    npm run build      # static site in dist/ (works on itch.io or any web host)
    npm test           # rules tests
    npm run balance    # a bot plays every level and prints win rates
    npm run opening    # how stressful the first two minutes are for a slow player
    npm run publish-game  # put the built game on GitHub Pages, see tools/publish.sh
    npm run endless    # a stronger bot plays endless mode with and without upgrades

**Controls:** click a card or press 1-8, then click a slot. Touch volts to collect them. E upgrades, U unplugs, right-click or Esc cancels, P pauses.

**Upgrades:** pick the green arrow (or press E) and click a component. It has three levels, and each upgrade also repairs it.
The tool stays in your hand until you right-click or press Esc. Energy Drinks are upgraded by clicking their card with the tool.
Upgrades last until the level ends.

**Bulldozers:** a Blue Screen that has finished booting destroys one. An upgraded Chonk Sink holds one back for 6 to 10 seconds.

**Testing shortcuts:** `?level=7` opens a level directly, `?unlock` opens all levels.

## Where things are

| Path | What |
| --- | --- |
| `src/sim/data.ts` | Every balance number, card, enemy and level. Start here. |
| `src/sim/sim.ts` | The rules, with no graphics |
| `src/scenes/views.ts`, `sprites.ts` | Character animation and sprite sheets |
| `src/scenes/game.ts` | Input, HUD and effects |
| `tools/art/` | All artwork, as Blender scripts. See below. |
| `tools/gen_audio.sh`, `pack_audio.sh` | Regenerate sound with a local ComfyUI and convert it |

## Changing the artwork

Every picture is a 3D model built by code and rendered with Blender 5.3. No image generators.

| File | What |
| --- | --- |
| `kit.py` | Shapes, materials, faces, camera and lights |
| `people.py`, `machines.py`, `parts.py`, `house.py` | Humans, bulldozer and data center, defenders and props, the map |
| `upgrades.py` | Level 2 and 3 of every defender, such as `gpu2` and `gpu3` |
| `try.py` | Quick look at single poses, such as `tusk:.5:attack:hurt` |
| `render.py` | Renders all animation frames to `art/raw/frames` (about 20 minutes). Add `-- jensen` to do one character. |
| `pack.py` | Packs the frames into `public/assets/img` and writes `src/art.json`. Needs Python with Pillow. |

    blender -b --factory-startup -P tools/art/render.py -- jensen
    python tools/art/pack.py

## Credits and licenses

Art: made with Blender scripts in this repository. Music: ACE-Step 1.5. Sound effects: Stable Audio 3 Small. Voice: Kokoro (Apache-2.0).
Fonts: Lilita One and Nunito (OFL). Engine: Phaser (MIT).
Characters are parodies. Not affiliated with or endorsed by any person, company or other game.
