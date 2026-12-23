#!/usr/bin/env bash
# Regenerates all audio locally (Stable Audio 3, ACE-Step 1.5, Kokoro). Needs ComfyUI running.
PY=/d/AI/ComfyUI_windows_portable/python_embeded/python.exe
OUT="$(cygpath -w "$(pwd)/art/raw/audio")"
sfx(){ "$PY" 'D:\AI\tools\comfy.py' audio sfx "$2 Length: $3 seconds" --seconds "$3" --batch 2 --trim --name "$1" --out "$OUT"; }
music(){ "$PY" 'D:\AI\tools\comfy.py' audio music "$2" --seconds "$3" --bpm "$4" --key "$5" --trim --name "$1" --out "$OUT"; }
sfx shoot "Single crisp computer mouse click with a tiny cartoon pop, dry, close." 1
sfx hit "Soft cartoon thud of a small plastic object hitting a suit jacket, dry, short." 1
sfx clank "Small object pinging off a metal safe door, bright metallic clank, dry." 1
sfx chomp "Cartoon crunchy bite on hard plastic electronics, crackle and snap, dry." 1
sfx place "Computer component snapping firmly into a motherboard slot, satisfying plastic click, dry." 1
sfx volt "Bright magical electric coin pickup chime, short sparkling zap, arcade." 1
sfx boom "Huge cartoon bomb explosion, deep bass boom with debris." 3
sfx bsod "Computer error glitch buzz followed by a heavy digital explosion, distorted." 2
sfx laser "Retro arcade laser gun shot, zap, pew." 1
sfx splash "Small cartoon water splat, icy sparkle, short, dry." 1
sfx vacuum "Robot vacuum cleaner motor revving up and speeding past, whoosh, doppler." 3
sfx alarm "Dramatic warning siren, two rising alarm blasts, arcade game." 3
sfx crush "Metal car being crushed, loud crunch." 2
sfx unplug "Pulling a plug from a socket, quick pop with small electric spark." 1
music mus_menu "playful sneaky comedy funk, pizzicato strings, slap bass, chiptune accents, vibraphone, quirky video game menu theme, instrumental" 75 105 "A minor"
music mus_game "quirky tense strategy game music, marimba, clarinet, chiptune arpeggio, light electronic drums, spooky playful, instrumental" 100 112 "D minor"
music mus_boss "intense comedic boss battle, chiptune metal guitar, brass stabs, fast electronic drums, villain waltz twist, instrumental" 90 150 "E minor"
music jin_win "triumphant short victory fanfare, chiptune and brass, joyful ending, instrumental" 10 130 "C major"
music jin_lose "sad comedic trombone failure jingle, descending, slow ending, instrumental" 10 80 "C minor"
