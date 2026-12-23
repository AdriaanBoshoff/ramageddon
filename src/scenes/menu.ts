import Phaser from 'phaser';
import { music, toggleMute } from '../audio.ts';
import { save } from '../save.ts';
import { LEVELS } from '../sim/data.ts';
import { body, button, panel, title } from '../ui.ts';

export class MenuScene extends Phaser.Scene {
  constructor() { super('menu'); }

  create(data: { levels?: boolean }): void {
    music(this, 'mus_menu');
    const bg = this.add.image(960, 540, 'title').setDisplaySize(1920, 1088);
    this.tweens.add({ targets: bg, scale: bg.scale * 1.04, duration: 14000, yoyo: true, repeat: -1, ease: 'Sine.inOut' });
    if (data.levels) this.showLevels(); else this.showTitle();
    const mute = button(this, 1850, 1020, 90, 70, save.muted ? 'OFF' : 'ON', () => {
      (mute.getData('label') as Phaser.GameObjects.Text).setText(toggleMute(this) ? 'OFF' : 'ON');
    }, 0x3d4b5f, 28);
    body(this, 1745, 1020, 'Sound', 24);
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
      t.setScale(0);
      this.tweens.add({ targets: t, scale: 1, delay: 150 + i * 170, duration: 420, ease: 'Back.out' });
    });
    const memory = this.add.image(1000, 466, 'ram').setScale(0.32).setAngle(-9);
    this.tweens.add({ targets: memory, y: 445, angle: -5, duration: 1800, yoyo: true, repeat: -1, ease: 'Sine.inOut' });
    const next = LEVELS.find((l) => l.id === save.level) ?? LEVELS[0];
    button(this, 960, 900, 420, 110, save.level > 1 ? 'CONTINUE' : 'PLAY', () => this.scene.start('game', { level: next }), 0x2fa84f, 60);
    button(this, 960, 1010, 260, 70, 'LEVELS', () => this.scene.restart({ levels: true }), 0x3b6fd1, 34);
  }

  private showLevels(): void {
    this.add.rectangle(960, 540, 1920, 1080, 0x0a0d13, 0.6);
    title(this, 960, 110, 'Choose a level', 80);
    LEVELS.forEach((level, i) => {
      const x = 330 + (i % 4) * 420;
      const y = 370 + Math.floor(i / 4) * 340;
      const open = level.id <= save.level;
      const gold = level.boss || level.endless;
      const card = this.add.container(x, y, [
        panel(this, 0, 0, 380, 290, open ? (gold ? 0x5a3a12 : 0x1f3b2a) : 0x1b222d, open ? (gold ? 0xffd23f : 0x39d353) : 0x3d4b5f),
        title(this, 0, -78, level.endless ? '∞' : String(level.id), 80, open ? '#ffffff' : '#66758a'),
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
