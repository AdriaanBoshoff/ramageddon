# RAMageddon

A lane-defense joke game. Living PC parts protect your RAM from millionaires who want to build data centers.
Built with Phaser 4, TypeScript and Vite. No accounts, servers or paid services.

    npm install
    npm run dev        # http://localhost:5199, also reachable from other devices on your network
    npm run build      # static site in dist/ (works on itch.io or any web host)
    npm test           # rules tests
    npm run balance    # a bot plays every level and prints win rates

**Controls:** click a card or press 1-8, then click a slot. Touch volts to collect them. U unplugs, right-click or Esc cancels, P pauses.

**Testing shortcuts:** `?level=7` opens a level directly, `?unlock` opens all levels.

## Where things are

| Path | What |
| --- | --- |
| `src/sim/data.ts` | Every balance number, card, enemy and level. Start here. |
| `src/sim/sim.ts` | The rules, with no graphics |
| `src/scenes/views.ts` | Character animation |
| `src/scenes/game.ts` | Input, HUD and effects |
| `tools/gen_art.py`, `gen_audio.sh` | Regenerate assets with a local ComfyUI. Run one at a time: together they can exhaust the GPU. |
| `tools/pack.py`, `pack_audio.sh` | Turn `art/raw` (not in git) into the files in `public/assets` |

## Credits and licenses

Art: FLUX.2 klein 4B (Apache-2.0). Music: ACE-Step 1.5. Sound effects: Stable Audio 3 Small. Voice: Kokoro (Apache-2.0).
Fonts: Lilita One and Nunito (OFL). Engine: Phaser (MIT).
Characters are parodies. Not affiliated with or endorsed by any person, company or other game.
