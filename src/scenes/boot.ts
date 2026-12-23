import Phaser from 'phaser';
import art from '../art.json';
import { MUSIC, SFX, VOICES } from '../audio.ts';
import { LEVELS } from '../sim/data.ts';
import { save } from '../save.ts';
import { title } from '../ui.ts';

export class BootScene extends Phaser.Scene {
  constructor() { super('boot'); }

  preload(): void {
    title(this, 960, 470, 'Installing drivers...', 56);
    this.add.rectangle(960, 560, 608, 36, 0x1b222d).setStrokeStyle(4, 0x3d4b5f);
    const bar = this.add.rectangle(660, 560, 1, 24, 0x39d353).setOrigin(0, 0.5);
    this.load.on('progress', (p: number) => { bar.width = 600 * p; });
    for (const [key, entry] of Object.entries(art)) {
      if (key === 'board') this.load.image(key, 'assets/img/bedroom.webp');
      else if (key === 'vacuum') this.load.image(key, 'assets/img/sweeper.webp');
      else if (key === 'ram') this.load.svg(key, 'assets/img/dimm.svg');
      else if ('svg' in entry) this.load.svg(key, `assets/img/${key}.svg`);
      else this.load.image(key, `assets/img/${key}.webp`);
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
    g.destroy();

    const id = Number(new URLSearchParams(location.search).get('level'));
    const level = LEVELS.find((l) => l.id === id);
    if (level) this.scene.start('game', { level });
    else this.scene.start('menu');
  }
}
