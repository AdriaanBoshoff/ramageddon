import Phaser from 'phaser';
import { music, toggleMute } from '../audio.ts';
import { save } from '../save.ts';
import { LEVELS } from '../sim/data.ts';
import { body, button, panel, title } from '../ui.ts';
import { ART, pose, sheetKey, still } from './sprites.ts';

export class MenuScene extends Phaser.Scene {
  private actors: { img: Phaser.GameObjects.Image; key: string; anim: string; rate: number; phase: number }[] = [];

  constructor() { super('menu'); }

  create(data: { levels?: boolean }): void {
    music(this, 'mus_menu');
    this.add.image(960, 540, 'board');
    this.actors = [];
    if (data.levels) this.add.rectangle(960, 540, 1920, 1080, 0x0a0d13, 0.72); else this.showCast();
    if (data.levels) this.showLevels(); else this.showTitle();
    const mute = button(this, 1850, 1020, 90, 70, save.muted ? 'OFF' : 'ON', () => {
      (mute.getData('label') as Phaser.GameObjects.Text).setText(toggleMute(this) ? 'OFF' : 'ON');
    }, 0x3d4b5f, 28).setDepth(200);
    body(this, 1745, 1020, 'Sound', 24).setDepth(200);
  }

  /** The real characters act out the game behind the title. */
  private showCast(): void {
    const sky = this.add.graphics().fillGradientStyle(0x141a3a, 0x141a3a, 0x141a3a, 0x141a3a, 0.96, 0.96, 0, 0).fillRect(0, 0, 1920, 520).setDepth(20);
    sky.setBlendMode(Phaser.BlendModes.NORMAL);
    const put = (key: string, anim: string, x: number, y: number, size: number, rate: number) => {
      this.add.image(x, y, 'fx_shadow').setScale(size / 90, size / 100).setDepth(30 + y / 10 - 0.1);
      const img = pose(this.add.image(x, y, sheetKey(key, 0)), key, anim).setScale(size / ART[key].ppu).setDepth(30 + y / 10);
      this.actors.push({ img, key, anim, rate, phase: Math.random() });
    };
    put('ram', 'act', 300, 700, 150, 0.9);
    put('gpu', 'idle', 640, 640, 150, 0.4); put('heatsink', 'idle', 760, 800, 150, 0.4); put('mouse', 'idle', 560, 850, 150, 0.4);
    put('psu', 'idle', 330, 960, 150, 0.4); put('keyboard', 'idle', 140, 860, 150, 0.4);
    put('boss', 'walk', 1590, 720, 150, 0.4); put('jensen', 'walk', 1180, 700, 140, 0.45); put('zuck', 'walk', 1365, 900, 140, 0.45);
    put('tusk', 'walk', 1610, 1000, 140, 0.45); put('investor', 'walk', 1190, 940, 125, 0.5); put('hardhat', 'walk', 1810, 860, 125, 0.5);
  }

  override update(_time: number, delta: number): void {
    for (const a of this.actors) { a.phase += (a.rate * delta) / 1000; pose(a.img, a.key, a.anim, a.phase); }
  }

  private showTitle(): void {
    // Two colors in one word: place both halves around the center by their measured widths.
    const ram = title(this, 0, 190, 'RAM', 210, '#7dff6b');
    const ageddon = title(this, 0, 190, 'ageddon', 210, '#ffd23f');
    const overlap = 26; // the thick outlines share this space
    const left = 960 - (ram.width + ageddon.width - overlap) / 2;
    ram.x = left + ram.width / 2;
    ageddon.x = left + ram.width - overlap + ageddon.width / 2;
    const tagline = title(this, 960, 335, 'Gamers vs. Millionaires', 60);
    [ageddon, ram, tagline].forEach((t, i) => {
      t.setScale(0).setDepth(200);
      this.tweens.add({ targets: t, scale: 1, delay: 150 + i * 170, duration: 420, ease: 'Back.out' });
    });
    const next = LEVELS.find((l) => l.id === save.level) ?? LEVELS[0];
    button(this, 960, 900, 420, 110, save.level > 1 ? 'CONTINUE' : 'PLAY', () => this.scene.start('game', { level: next }), 0x2fa84f, 60).setDepth(200);
    button(this, 960, 1010, 260, 70, 'LEVELS', () => this.scene.restart({ levels: true }), 0x3b6fd1, 34).setDepth(200);
  }

  /** Shows who waits at the end of a level. Locked levels only show an outline. */
  private portrait(boss: string, open: boolean): Phaser.GameObjects.Image {
    const img = still(this, 90, -84, boss, 170);
    return open ? img : img.setTint(0x0c1017).setTintMode(Phaser.TintModes.FILL);
  }

  private showLevels(): void {
    title(this, 960, 110, 'Choose a level', 80);
    LEVELS.forEach((level, i) => {
      const x = 330 + (i % 4) * 420;
      const y = 370 + Math.floor(i / 4) * 340;
      const open = level.id <= save.level;
      const gold = level.boss || level.endless;
      const card = this.add.container(x, y, [
        panel(this, 0, 0, 380, 290, open ? (gold ? 0x5a3a12 : 0x1f3b2a) : 0x1b222d, open ? (gold ? 0xffd23f : 0x39d353) : 0x3d4b5f),
        ...(level.boss ? [this.portrait(level.boss, open)] : []),
        title(this, level.boss ? -110 : 0, -78, level.endless ? '∞' : String(level.id), 80, open ? '#ffffff' : '#66758a'),
        title(this, 0, 0, level.name, 34, open ? '#ffffff' : '#66758a'),
        body(this, 0, 72, open ? (level.endless && save.bestWave ? `Best: wave ${save.bestWave}` : level.intro) : `Beat level ${level.id - 1} first`, 20, 330, open ? '#d5deea' : '#66758a'),
      ]);
      if (!open) return;
      card.setSize(380, 290).setInteractive({ useHandCursor: true });
      card.on('pointerover', () => card.setScale(1.04)).on('pointerout', () => card.setScale(1));
      card.on('pointerdown', () => this.scene.start('game', { level }));
    });
    button(this, 960, 980, 240, 76, 'BACK', () => this.scene.restart({}), 0x3d4b5f);
  }
}
