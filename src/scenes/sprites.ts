// Sprite sheets made by tools/art. art.json says where each animation starts and where the feet are.
import Phaser from 'phaser';
import art from '../art.json';

interface Sheet { w: number; h: number; ppu: number; ox: number; oy: number; sheets: number; anims: Record<string, number[]> }
export const ART = art as unknown as Record<string, Sheet>;

export const hasAnim = (key: string, anim: string): boolean => anim in ART[key].anims;
export const sheetKey = (key: string, sheet: number): string => `${key}_${sheet}`;

/** Texture and frame for a point in an animation. Phase 0..1 is one loop. */
function frameAt(key: string, anim: string, phase: number): [string, number] {
  const [sheet, start, count] = ART[key].anims[anim];
  return [sheetKey(key, sheet), start + (Math.floor((((phase % 1) + 1) % 1) * count) % count)];
}

/** Shows one frame, standing on the image's position. */
export function pose(img: Phaser.GameObjects.Image, key: string, anim = 'idle', phase = 0): Phaser.GameObjects.Image {
  const [texture, frame] = frameAt(key, anim, phase);
  if (img.texture.key !== texture) img.setTexture(texture, frame); else if (img.frame.name !== String(frame)) img.setFrame(frame, false, false);
  return img.setOrigin(ART[key].ox, ART[key].oy);
}

/** A still picture, `height` pixels tall, centered on x, y unless it should stand there. */
export function still(scene: Phaser.Scene, x: number, y: number, key: string, height: number, stand = false): Phaser.GameObjects.Image {
  const img = pose(scene.add.image(x, y, sheetKey(key, 0), 0), key, Object.keys(ART[key].anims)[0]).setScale(height / ART[key].h);
  return stand ? img : img.setOrigin(0.5);
}

/** An animated picture that crossfades when the animation changes. */
export class Sprite {
  readonly img: Phaser.GameObjects.Image;
  private old: Phaser.GameObjects.Image;
  private fade = 0;
  private now = '';
  constructor(scene: Phaser.Scene, key: string, anim: string) {
    this.img = pose(scene.add.image(0, 0, sheetKey(key, 0)), key, anim);
    this.old = scene.add.image(0, 0, sheetKey(key, 0)).setVisible(false);
  }
  addTo(c: Phaser.GameObjects.Container): void { c.add([this.img, this.old]); }
  show(key: string, anim: string, phase: number): void {
    const next = key + anim;
    if (this.now && this.now !== next) {
      this.old.setTexture(this.img.texture.key, this.img.frame.name).setOrigin(this.img.originX, this.img.originY);
      this.fade = 1;
    }
    this.now = next;
    pose(this.img, key, anim, phase);
  }
  /** Call after moving `img`, so the fading picture follows it. */
  sync(dt: number): void {
    this.fade = Math.max(0, this.fade - dt * 8);
    this.old.setVisible(this.fade > 0);
    if (this.fade > 0) this.old.setPosition(this.img.x, this.img.y).setRotation(this.img.rotation).setScale(this.img.scaleX, this.img.scaleY).setAlpha(this.fade * this.img.alpha);
  }
  hideOld(): void { this.fade = 0; this.old.setVisible(false); }
}
