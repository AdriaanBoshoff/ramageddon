import Phaser from 'phaser';
import { sfx } from './audio.ts';

export const TITLE_FONT = '"Lilita One"';
export const BODY_FONT = 'Nunito';

export function title(scene: Phaser.Scene, x: number, y: number, text: string, size = 48, color = '#ffffff'): Phaser.GameObjects.Text {
  return scene.add.text(x, y, text, { fontFamily: TITLE_FONT, fontSize: size, color, stroke: '#12161d', strokeThickness: Math.max(4, size / 7), align: 'center' }).setOrigin(0.5);
}

export function body(scene: Phaser.Scene, x: number, y: number, text: string, size = 26, width = 900, color = '#e8edf4'): Phaser.GameObjects.Text {
  return scene.add.text(x, y, text, { fontFamily: BODY_FONT, fontStyle: '800', fontSize: size, color, align: 'center', wordWrap: { width } }).setOrigin(0.5);
}

export function panel(scene: Phaser.Scene, x: number, y: number, w: number, h: number, fill = 0x1b222d, edge = 0x3d4b5f, alpha = 0.95): Phaser.GameObjects.Graphics {
  return scene.add.graphics({ x, y })
    .fillStyle(0x000000, 0.35).fillRoundedRect(-w / 2 + 3, -h / 2 + 7, w, h, 18)
    .fillStyle(fill, alpha).fillRoundedRect(-w / 2, -h / 2, w, h, 18)
    .lineStyle(4, edge, 1).strokeRoundedRect(-w / 2, -h / 2, w, h, 18);
}

export function button(scene: Phaser.Scene, x: number, y: number, w: number, h: number, label: string, onClick: () => void, fill = 0x2fa84f, size = 36): Phaser.GameObjects.Container {
  const edge = Phaser.Display.Color.IntegerToColor(fill).brighten(22).color;
  const text = title(scene, 0, -2, label, size);
  const c = scene.add.container(x, y, [panel(scene, 0, 0, w, h, fill, edge, 1), text]);
  c.setSize(w, h).setInteractive({ useHandCursor: true });
  c.setData('label', text);
  c.on('pointerover', () => scene.tweens.add({ targets: c, scale: 1.05, duration: 90 }));
  c.on('pointerout', () => scene.tweens.add({ targets: c, scale: 1, duration: 90 }));
  c.on('pointerdown', (_p: unknown, _x: unknown, _y: unknown, ev: Phaser.Types.Input.EventData) => {
    ev.stopPropagation();
    sfx(scene, 'place', 0.4);
    onClick();
  });
  return c;
}
