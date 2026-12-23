// Turns one simulation object into something animated on screen.
import Phaser from 'phaser';
import art from '../art.json';
import { ENEMIES } from '../sim/data.ts';
import type { DefenderId, EnemyId } from '../sim/data.ts';
import type { Defender, Enemy } from '../sim/sim.ts';

export const BOARD = { x: 400, y: 212, cw: 150, ch: 160 };
export const px = (x: number): number => BOARD.x + x * BOARD.cw;
/** Where feet touch the ground in a lane. */
export const footY = (lane: number): number => BOARD.y + (lane + 0.9) * BOARD.ch;
export const laneDepth = (lane: number): number => 100 + lane * 10;

type Art = Record<string, { w: number; h: number; hipX?: number; hipY?: number }>;
const ART = art as Art;

const DEFENDER_HEIGHT: Record<DefenderId, number> = { psu: 128, mouse: 128, heatsink: 146, bsod: 88, aio: 132, energy: 146, gpu: 142, keyboard: 138 };
const ENEMY_HEIGHT: Record<EnemyId, number> = { investor: 196, hardhat: 196, vault: 196, crypto: 188, parachute: 196, bulldozer: 212, jensen: 285, boss: 560 };
const LEGS = new Set(['investor', 'hardhat', 'vault', 'ceo', 'jensen']);

function flash(img: Phaser.GameObjects.Image, on: boolean, base: number | null): void {
  if (on) img.setTint(0xffffff).setTintMode(Phaser.TintModes.FILL);
  else { img.setTintMode(Phaser.TintModes.MULTIPLY); if (base === null) img.clearTint(); else img.setTint(base); }
}

export class DefenderView {
  readonly root: Phaser.GameObjects.Container;
  readonly img: Phaser.GameObjects.Image;
  private scale: number;
  private kick = 0;
  private flashT = 0;
  private pose = 0;
  private phase = Math.random() * 7;
  readonly model: Defender;

  constructor(scene: Phaser.Scene, model: Defender) {
    this.model = model;
    this.scale = DEFENDER_HEIGHT[model.id] / ART[model.id].h;
    const shadow = scene.add.image(0, 0, 'fx_shadow').setScale(0.85, 0.8);
    this.img = scene.add.image(0, 6, this.idleKey()).setOrigin(0.5, 1);
    this.root = scene.add.container(px(model.col + 0.5), footY(model.lane), [shadow, this.img]).setDepth(laneDepth(model.lane) + 1);
    this.root.setScale(0.6, 1.3);
    scene.tweens.add({ targets: this.root, scaleX: 1, scaleY: 1, duration: 320, ease: 'Back.out' });
  }

  private idleKey(): string {
    const { id, hp, maxHp, armed } = this.model;
    if (id === 'bsod') return armed ? 'bsod' : 'bsod_b';
    if (id === 'heatsink') return hp > maxHp * 0.66 ? 'heatsink' : hp > maxHp * 0.33 ? 'heatsink_b' : 'heatsink_c';
    return id;
  }

  fire(): void { this.kick = 1; this.pose = 0.22; }
  hurt(): void { this.flashT = 0.12; }

  update(t: number, dt: number): void {
    this.kick = Math.max(0, this.kick - dt * 5);
    this.pose -= dt;
    this.flashT -= dt;
    const { id, timer } = this.model;
    // Generators and beams telegraph the last moment before they act.
    const charging = (id === 'psu' && timer < 0.6) || (id === 'gpu' && timer > 0 && timer < 0.35);
    const key = (this.pose > 0 || charging) && ART[id + '_b'] && id !== 'bsod' && id !== 'heatsink' ? id + '_b' : this.idleKey();
    this.img.setTexture(key);
    const bob = Math.sin(t * 3 + this.phase) * 0.022;
    let sx = 1 - bob + this.kick * 0.1;
    let sy = 1 + bob - this.kick * 0.08;
    if (id === 'energy') { const k = 1.1 - Math.max(0, timer); sx = sy = 1 + k * 0.35; this.img.x = Math.sin(t * 70) * 5 * k; }
    else this.img.x = -this.kick * 10;
    // Damaged and variant frames share a canvas with the base pose, so one scale fits all of them.
    this.img.setScale(this.scale * sx, this.scale * sy);
    // Bites land many times a second, so damage is a small shake and a red tint, not a white flash.
    if (this.flashT > 0) { this.img.setTint(0xffb0a0); this.img.x += Math.sin(t * 60) * 3; } else this.img.clearTint();
  }

  destroy(): void { this.root.destroy(); }
}

export class EnemyView {
  readonly root: Phaser.GameObjects.Container;
  readonly model: Enemy;
  private scene: Phaser.Scene;
  private body: Phaser.GameObjects.Image;
  private legs: Phaser.GameObjects.Image[] = [];
  private chute?: Phaser.GameObjects.Image;
  private shadow: Phaser.GameObjects.Image;
  private skin = '';
  private scale = 1;
  private flashT = 0;
  private walk = Math.random() * 6;
  private special = 0;

  constructor(scene: Phaser.Scene, model: Enemy) {
    this.scene = scene;
    this.model = model;
    this.shadow = scene.add.image(0, 0, 'fx_shadow').setScale(model.id === 'boss' ? 4 : model.id === 'bulldozer' ? 1.7 : 1, model.id === 'boss' ? 3 : 1);
    this.body = scene.add.image(0, 0, 'investor').setOrigin(0.5, 1);
    this.root = scene.add.container(px(model.x), footY(model.lane), [this.shadow, this.body]);
    this.setSkin(model.id === 'parachute' ? 'ceo' : model.id);
    if (model.id === 'parachute') {
      this.chute = scene.add.image(0, -330, 'chute').setOrigin(0.5, 1);
      this.chute.setScale(300 / this.chute.width);
      this.root.add(this.chute);
    }
    this.root.setDepth(laneDepth(Math.min(4, model.lane + (ENEMIES[model.id].laneReach ?? 0))) + 3);
    if (model.id === 'boss') this.root.y = footY(3) + 20;
  }

  private setSkin(skin: string): void {
    this.skin = skin;
    const height = ENEMY_HEIGHT[this.model.id];
    // Investor, hard hat and vault share one crop, so losing the armour doesn't resize the body.
    this.scale = height / ART[skin].h;
    this.legs.forEach((l) => l.destroy());
    this.legs = [];
    if (LEGS.has(skin)) {
      const a = ART[skin];
      for (const part of ['legB', 'legF']) {
        const leg = this.scene.add.image((a.hipX! - a.w / 2) * this.scale, (a.hipY! - a.h) * this.scale, `${skin === 'hardhat' || skin === 'vault' ? 'investor' : skin}_${part}`);
        leg.setOrigin(a.hipX! / a.w, a.hipY! / a.h).setScale(this.scale);
        this.root.addAt(leg, 1);
        this.legs.push(leg);
      }
    }
  }

  hit(): void { this.flashT = 0.06; }
  loseArmor(): void { this.setSkin('investor'); }
  land(): void {
    const c = this.chute;
    if (c) this.scene.tweens.add({ targets: c, y: -560, x: 120, alpha: 0, angle: 25, duration: 700, onComplete: () => c.destroy() });
    this.chute = undefined;
  }
  cast(): void { this.special = 1.5; }

  update(t: number, dt: number): void {
    const m = this.model;
    const slow = m.slow > 0;
    this.flashT -= dt;
    this.special -= dt;
    const air = Math.max(0, m.air);
    this.root.x = px(m.x);
    this.shadow.setAlpha(air > 0 ? 0.35 + 0.65 * (1 - air / 3.5) : 1);

    const casting = this.special > 0 && ART[`${this.skin}_s`];
    const still = m.eating || air > 0 || casting;
    const pose = casting ? `${this.skin}_s` : air > 0 ? 'ceo_air' : m.eating && ART[`${this.skin}_e`] ? `${this.skin}_e` : null;
    this.legs.forEach((l) => l.setVisible(!pose));
    const wasX = this.body.x;
    this.body.setTexture(pose ?? (this.legs.length ? `${this.skin}_torso` : this.skin)).setScale(this.scale);
    this.body.x = wasX;

    if (!still) this.walk += dt * (slow ? 0.5 : 1) * m.speed * 21;
    const swing = (1 - Math.cos(this.walk)) / 2;
    if (this.legs.length && !pose) {
      const [back, front] = this.legs;
      const reach = 0.95;
      front.rotation = -swing * reach;
      back.rotation = swing * reach;
      const lift = Math.sin(this.walk);
      const hip = (ART[this.skin].hipY! - ART[this.skin].h) * this.scale;
      const bob = -Math.sin(swing * Math.PI) * 5;
      front.y = hip + bob - Math.max(0, -lift) * 7;
      back.y = hip + bob - Math.max(0, lift) * 7;
      this.body.y = bob;
      this.body.rotation = Math.sin(this.walk) * 0.035;
      this.body.x = 0;
    } else if (m.eating) {
      const chomp = Math.sin(t * (slow ? 7 : 13));
      this.body.rotation = chomp * 0.05;
      this.body.x = -5 + chomp * 4;
      this.body.y = 0;
    } else if (air > 0) {
      const high = (air / 3.5) * 900;
      this.body.y = -high;
      this.body.rotation = Math.sin(t * 2.2) * 0.12;
      if (this.chute) { this.chute.y = -high - 150; this.chute.rotation = Math.sin(t * 2.2) * 0.1; }
    } else if (m.id === 'boss') {
      const stomp = Math.abs(Math.sin(t * 1.6));
      this.body.y = -stomp * 14;
      this.body.rotation = Math.sin(t * 1.6) * 0.022;
      this.body.setScale(this.scale * (1 + stomp * 0.012), this.scale * (1 - stomp * 0.012));
    } else if (m.id === 'bulldozer') {
      this.body.y = Math.sin(t * 38) * 1.6;
      this.body.rotation = Math.sin(t * 3) * 0.012;
    } else if (m.id === 'crypto') {
      this.body.y = -12 + Math.sin(t * 4) * 6;
      this.body.rotation = Math.sin(t * 3) * 0.05;
    } else { this.body.y = 0; this.body.rotation = 0; }

    const tint = slow ? 0x8fd0ff : null;
    for (const img of [this.body, ...this.legs]) flash(img, this.flashT > 0, tint);
  }

  /** Knocked over, or charred by an explosion. The view removes itself. */
  die(blast: boolean): void {
    this.chute?.destroy();
    this.legs.forEach((l) => l.setRotation(0));
    for (const img of [this.body, ...this.legs]) {
      if (blast) img.setTint(0x1a1a1f).setTintMode(Phaser.TintModes.FILL); else flash(img, false, null);
    }
    const big = this.model.id === 'boss' || this.model.id === 'bulldozer';
    this.scene.tweens.add({
      targets: this.root, angle: blast || big ? 0 : 82, alpha: { value: 0, delay: big ? 700 : 380, duration: 350 },
      scaleY: blast ? 0.7 : 1, y: this.root.y + (big ? 30 : -6), duration: big ? 900 : 420, ease: 'Bounce.out', onComplete: () => this.root.destroy(),
    });
  }
}

export const previewHeight = (id: DefenderId): number => DEFENDER_HEIGHT[id];
export const artScale = (id: string, height: number): number => height / ART[id].h;
