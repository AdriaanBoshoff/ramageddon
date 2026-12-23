import Phaser from 'phaser';
import { save, store } from './save.ts';

export const SFX = ['shoot', 'hit', 'clank', 'chomp', 'place', 'volt', 'boom', 'bsod', 'laser', 'splash', 'vacuum', 'alarm', 'crush', 'unplug'] as const;
export const VOICES = ['vo_wave', 'vo_final', 'vo_boss', 'vo_lose', 'vo_win', 'vo_ready'] as const;
export const MUSIC = ['mus_menu', 'mus_game', 'mus_boss', 'jin_win', 'jin_lose'] as const;
type Key = (typeof SFX)[number] | (typeof VOICES)[number] | (typeof MUSIC)[number];

const lastPlayed = new Map<string, number>();
let current: { key: string; sound: Phaser.Sound.BaseSound } | null = null;

/** Plays a sound with slight pitch variation. Repeats within `gap` ms are dropped so crowds don't turn into noise. */
export function sfx(scene: Phaser.Scene, key: Key, volume = 0.5, gap = 60): void {
  const now = performance.now();
  if (now - (lastPlayed.get(key) ?? -1e9) < gap || !scene.cache.audio.exists(key)) return;
  lastPlayed.set(key, now);
  const vary = !key.startsWith('vo_') && !key.startsWith('jin_');
  scene.sound.play(key, { volume, rate: vary ? Phaser.Math.FloatBetween(0.93, 1.08) : 1 });
}

export function music(scene: Phaser.Scene, key: Key | null, volume = 0.28): void {
  if (current?.key === key) return;
  current?.sound.destroy();
  current = null;
  if (!key || !scene.cache.audio.exists(key)) return;
  const sound = scene.sound.add(key, { loop: true, volume });
  sound.play();
  current = { key, sound };
}

export function toggleMute(scene: Phaser.Scene): boolean {
  store({ muted: !save.muted });
  scene.sound.mute = save.muted;
  return save.muted;
}
