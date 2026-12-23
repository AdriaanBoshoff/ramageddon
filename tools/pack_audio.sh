#!/usr/bin/env bash
# art/raw audio -> public/assets/audio/*.mp3. Usage: tools/pack_audio.sh [name=take ...], e.g. boom=1
set -e; OUT=public/assets/audio; mkdir -p $OUT; declare -A T; for a in "$@"; do T[${a%=*}]=${a#*=}; done
for f in art/raw/audio/*_00.wav; do n=$(basename $f _00.wav); src=art/raw/audio/${n}_0${T[$n]:-0}.wav
  case $n in mus_*) q="-b:a 112k";; jin_*) q="-b:a 128k -af loudnorm=I=-16";; *) q="-b:a 96k -ac 1 -af silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-18:TP=-1.5";; esac
  ffmpeg -v error -y -i "$src" -ar 44100 $q $OUT/$n.mp3 & done
for f in art/raw/voice/*.wav; do ffmpeg -v error -y -i $f -ar 44100 -b:a 96k -af loudnorm=I=-14:TP=-1.5 $OUT/$(basename $f .wav).mp3 & done
wait; du -sh $OUT; ls $OUT | wc -l
