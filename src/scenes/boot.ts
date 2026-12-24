import Phaser from 'phaser';
import { MUSIC, SFX, VOICES } from '../audio.ts';
import { LEVELS } from '../sim/data.ts';
import { save } from '../save.ts';
import { title } from '../ui.ts';
import { ART, sheetKey } from './sprites.ts';

export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }

  preload(): void {
    title(this, 960, 470, 'Installing drivers...', 56);
    this.add.rectangle(960, 560, 608, 36, 0x1b222d).setStrokeStyle(4, 0x3d4b5f);
    const bar = this.add.rectangle(660, 560, 1, 24, 0x39d353).setOrigin(0, 0.5);
    this.load.on('progress', (p: number) => { bar.width = 600 * p; });
    this.load.image('board', 'assets/img/board.webp');
    for (const [key, a] of Object.entries(ART)) {
      for (let i = 0; i < a.sheets; i++) this.load.spritesheet(sheetKey(key, i), `assets/img/${sheetKey(key, i)}.webp`, { frameWidth: a.w, frameHeight: a.h });
    }
    for (const key of [...SFX, ...VOICES, ...MUSIC]) this.load.audio(key, `assets/audio/${key}.mp3`);
  }

  create(): void {
    this.sound.mute = save.muted;
    // Small effect textures are cheaper to draw in code than to ship as files.
    const g = this.make.graphics({}, false);
    const bake = (key: string, w: number, h: number, draw: () => void) => { g.clear(); draw(); g.generateTexture(key, w, h); };
    bake('fx_dot', 32, 32, () => { for (let i = 8; i > 0; i--) g.fillStyle(0xffffff, 0.16).fillCircle(16, 16, i * 2); });
    bake('fx_chip', 14, 14, () => g.fillStyle(0xffffff).fillRoundedRect(0, 0, 14, 14, 3));
    bake('fx_bill', 40, 22, () => g.fillStyle(0x3f9b57).fillRect(0, 0, 40, 22).lineStyle(2, 0xc9f2cf).strokeRect(3, 3, 34, 16).fillStyle(0xc9f2cf).fillCircle(20, 11, 5));
    bake('fx_shadow', 160, 48, () => { for (let i = 10; i > 0; i--) g.fillStyle(0x000000, 0.075).fillEllipse(80, 24, i * 16, i * 4.8); });
    bake('fx_ice', 120, 46, () => {
      const spikes = [[4, 24, 16], [22, 40, 34], [44, 26, 22], [60, 44, 40], [86, 34, 28], [98, 20, 16]];
      for (const [x, w, h] of spikes) g.fillStyle(0xbfeaff, 0.92).fillTriangle(x, 46, x + w / 2, 46, x + w * 0.3, 46 - h).fillStyle(0x7cc8f5, 0.92).fillTriangle(x + w * 0.3, 46 - h, x + w / 2, 46, x + w * 0.24, 46);
    });
    bake('fx_up', 84, 92, () => {
      const arrow = (d: number, color: number) => g.fillStyle(color).fillTriangle(42, 2 + d, 4 + d, 44, 80 - d, 44).fillRect(24 + d, 40, 36 - d * 2, 48 - d);
      arrow(0, 0x10151c); arrow(6, 0x2fa84f);
      g.fillStyle(0x7dff6b).fillTriangle(42, 9, 14, 41, 42, 41).fillRect(30, 41, 9, 41);
    });
    g.destroy();

    const id = Number(new URLSearchParams(location.search).get('level'));
    const level = LEVELS.find((l) => l.id === id);
    if (level) this.scene.start('game', { level });
    else this.scene.start('menu');
  }
}
