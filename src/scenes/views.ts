// Turns one simulation object into something animated on screen.
import Phaser from 'phaser';
import { DEFENDERS, ENEMIES, MAX_LEVEL } from '../sim/data.ts';
import type { DefenderId, EnemyId } from '../sim/data.ts';
import type { Defender, Enemy } from '../sim/sim.ts';
import { ART, Sprite, hasAnim, pose, sheetKey } from './sprites.ts';

export const BOARD = { x: 550, y: 212, cw: 130, ch: 160 };
export const px = (x: number): number => BOARD.x + x * BOARD.cw;
/** Where feet touch the ground in a lane. */
export const footY = (lane: number): number => BOARD.y + (lane + 0.9) * BOARD.ch;
export const laneDepth = (lane: number): number => 100 + lane * 10;

/** Every level has its own model: psu, psu2, psu3. */
export const skinOf = (id: DefenderId, level: number): string => (level > 1 ? id + level : id);

/** Size on screen: pixels per unit of the 3D models. */
const DEFENDER_SIZE = 100;
const ENEMY_SIZE: Record<EnemyId, number> = { investor: 96, hardhat: 96, vault: 96, crypto: 90, parachute: 96, bulldozer: 90, zuck: 128, tusk: 128, jensen: 128, boss: 150 };
/** Rough height above the feet, for health bars and effects. */
const ENEMY_TOP: Record<EnemyId, number> = { investor: 190, hardhat: 204, vault: 190, crypto: 206, parachute: 190, bulldozer: 214, zuck: 260, tusk: 260, jensen: 270, boss: 500 };
/** Walk cycles per lane cell. Slow bosses take quicker, shorter steps so they still move smoothly. */
const STEPS: Record<EnemyId, number> = { investor: 2.3, hardhat: 2.3, vault: 2.3, crypto: 1.3, parachute: 2.3, bulldozer: 9, zuck: 4, tusk: 4, jensen: 4, boss: 8 };
const SLOW_TINT = 0x86c8ff;
/** Ring and badge per level: blue for 2, gold for 3. */
export const LEVEL_COLORS = [0, 0, 0x45c8ff, 0xffc933];

/** A damped spring. Kicks add up and settle by themselves, so overlapping hits stay smooth. */
class Spring {
  value = 0;
  private speed = 0;
  private stiffness: number;
  private damping: number;
  constructor(stiffness = 260, damping = 16) { this.stiffness = stiffness; this.damping = damping; }
  kick(v: number): void { this.speed += v; }
  step(dt: number): number {
    // Small sub-steps keep it stable at low frame rates and 2x speed.
    for (let left = Math.min(dt, 0.2); left > 0; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120);
      this.speed += (-this.stiffness * this.value - this.damping * this.speed) * h;
      this.value += this.speed * h;
    }
    return this.value;
  }
}

/** Small health bar that shows after damage and fades away when things are calm. */
class HealthBar {
  readonly g: Phaser.GameObjects.Graphics;
  private shown = 1;
  private calm = 9;
  private last = 1;
  private stay: boolean;
  private width: number;
  constructor(scene: Phaser.Scene, y: number, width: number, stay: boolean) { this.g = scene.add.graphics({ x: 0, y }); this.width = width; this.stay = stay; }
  update(ratio: number, dt: number, armor = false): void {
    if (ratio < this.last - 0.001) this.calm = 0;
    this.last = ratio;
    this.calm += dt;
    this.shown += (ratio - this.shown) * Math.min(1, dt * 10);
    const alpha = ratio >= 0.999 ? 0 : this.stay ? 1 : Phaser.Math.Clamp(2.4 - this.calm, 0, 1);
    this.g.clear().setAlpha(alpha);
    if (alpha <= 0) return;
    const w = this.width;
    const color = armor ? 0xffd23f : this.shown > 0.6 ? 0x6fe05a : this.shown > 0.3 ? 0xffb02e : 0xff4d3a;
    this.g.fillStyle(0x10151c, 0.85).fillRoundedRect(-w / 2 - 3, -3, w + 6, 14, 6).fillStyle(color).fillRoundedRect(-w / 2, 0, Math.max(6, w * this.shown), 8, 4);
  }
}

const approach = (from: number, to: number, dt: number, rate = 14): number => from + (to - from) * (1 - Math.exp(-dt * rate));

export class DefenderView {
  readonly root: Phaser.GameObjects.Container;
  readonly model: Defender;
  private sprite: Sprite;
  private halo: Phaser.GameObjects.Image;
  private bar: HealthBar;
  private dial?: Phaser.GameObjects.Graphics;
  private ring: Phaser.GameObjects.Graphics;
  private badge: Phaser.GameObjects.Graphics;
  private grow = new Spring(220, 11);
  private scale: number;
  private recoil = new Spring();
  private jolt = new Spring(520, 13);
  private act = 1;
  private hurtT = 0;
  private phase = Math.random();

  constructor(scene: Phaser.Scene, model: Defender) {
    this.model = model;
    this.scale = DEFENDER_SIZE / ART[model.id].ppu;
    this.halo = scene.add.image(0, -62, 'fx_dot').setBlendMode(Phaser.BlendModes.ADD).setAlpha(0);
    this.sprite = new Sprite(scene, skinOf(model.id, model.level), 'idle');
    this.ring = scene.add.graphics();
    this.badge = scene.add.graphics({ x: 44, y: -14 });
    this.root = scene.add.container(px(model.col + 0.5), footY(model.lane), [scene.add.image(0, 0, 'fx_shadow').setScale(0.75, 0.8), this.ring, this.halo]).setDepth(laneDepth(model.lane) + 1);
    this.sprite.addTo(this.root);
    this.bar = new HealthBar(scene, 12, 78, true);
    this.root.add([this.bar.g, this.badge]);
    this.showLevel();
    if (model.id === 'bsod') this.root.add(this.dial = scene.add.graphics({ x: -48, y: -118 }));
    this.root.setScale(0.6, 1.3);
    scene.tweens.add({ targets: this.root, scaleX: 1, scaleY: 1, duration: 380, ease: 'Back.out' });
  }

  get hurtBadly(): boolean { return this.model.hp < this.model.maxHp * 0.5; }

  fire(): void { this.recoil.kick(-130); this.act = 0; }
  hurt(): void { this.hurtT = 0.16; this.jolt.kick(Math.random() < 0.5 ? -70 : 70); }

  upgrade(): void { this.grow.kick(4); this.showLevel(); }

  /** Besides their own model, upgraded parts get a coloured ring and chevrons, so the level is readable in a crowd. */
  private showLevel(): void {
    const { level } = this.model;
    this.ring.clear();
    this.badge.clear();
    if (level < 2) return;
    const color = LEVEL_COLORS[level];
    this.ring.fillStyle(color, 0.28).fillEllipse(0, -4, 112, 40).lineStyle(5, color).strokeEllipse(0, -4, 112, 40);
    this.badge.fillStyle(0x10151c, 0.9).fillCircle(0, 0, 19).lineStyle(3, color).strokeCircle(0, 0, 19).lineStyle(5, color);
    for (let i = 0; i < level - 1; i++) {
      const y = level === 2 ? 4 : 8 - i * 9;
      this.badge.beginPath().moveTo(-9, y).lineTo(0, y - 8).lineTo(9, y).strokePath();
    }
  }

  /** 0..1: how close a generator, laser or bomb is to going off. */
  private charge(): number {
    const { id, timer, armed } = this.model;
    if (id === 'psu') return Phaser.Math.Clamp(1 - timer / 2.5, 0, 1);
    if (id === 'gpu') return timer > 0 ? Phaser.Math.Clamp(1 - timer / 1.2, 0, 1) : 0.3;
    if (id === 'energy') return Phaser.Math.Clamp(1 - timer / DEFENDERS.energy.bomb!.fuse, 0, 1);
    return id === 'bsod' && armed ? 1 : 0;
  }

  update(t: number, dt: number): void {
    this.act += dt / 0.36;
    this.hurtT -= dt;
    const { id, timer, armed, hp, maxHp } = this.model;
    const skin = skinOf(id, this.model.level);
    const charge = this.charge();
    this.phase += dt / (id === 'energy' ? 0.9 : this.hurtBadly ? 1.5 : 2.4);
    if (id === 'psu' && timer < 0.36 && this.act >= 1) this.act = 0;

    const worn = id === 'heatsink' ? (hp > maxHp * 0.66 ? '' : hp > maxHp * 0.33 ? '_d' : '_w') : this.hurtBadly && hasAnim(skin, 'idle_d') ? '_d' : '';
    if (id === 'bsod') this.sprite.show(skin, armed ? 'act' : 'idle', this.phase * (armed ? 2 : 1));
    else if (this.act < 1 && hasAnim(skin, `act${worn}`)) this.sprite.show(skin, `act${worn}`, this.act);
    else this.sprite.show(skin, `idle${worn}`, this.phase);

    const img = this.sprite.img;
    const kick = this.recoil.step(dt);
    const jolt = this.jolt.step(dt);
    const breath = Math.sin(this.phase * Math.PI * 2);
    let sx = 1 - breath * 0.014 - kick * 0.006;
    let sy = 1 + breath * 0.02 + kick * 0.005;
    let shake = jolt;
    if (id === 'energy') { sx *= 1 + charge * 0.32; sy *= 1 + charge * 0.4; shake += Math.sin(t * 75) * 6 * charge; }
    if (id === 'psu') { sx *= 1 + charge * 0.05; sy *= 1 + charge * 0.05; }
    const size = 1 + this.grow.step(dt); // a short pop when the new model appears
    sx *= size;
    sy *= size;
    this.ring.setAlpha(this.model.level === MAX_LEVEL ? 0.8 + 0.2 * Math.sin(t * 3) : 0.85);
    img.setPosition(kick + shake, 0).setScale(this.scale * sx, this.scale * sy);
    img.rotation = breath * 0.012 + kick * 0.003 + (this.hurtBadly ? Math.sin(t * 31) * 0.008 : 0);

    // Glow: yellow while a generator fills up, orange for the laser, red for an armed mine or a lit bomb.
    const pulse = id === 'bsod' || id === 'energy' ? 0.55 + 0.45 * Math.sin(t * (id === 'bsod' ? 6 : 30)) : 1;
    this.halo.setTint(id === 'psu' ? 0xffe14d : id === 'gpu' ? 0xff8a2a : 0xff3b30).setAlpha(charge * 0.75 * pulse).setScale(4 + charge * 2.4);
    img.setTintMode(Phaser.TintModes.MULTIPLY);
    if (this.hurtT > 0) img.setTint(0xff9a8a);
    else if (id === 'energy' && Math.sin(t * 30) > 0.2) img.setTint(0xff9c8c);
    else img.clearTint();
    this.sprite.sync(dt);
    this.bar.update(id === 'energy' ? 1 : Math.max(0, hp) / maxHp, dt);

    if (this.dial) {
      this.dial.clear();
      if (!armed) {
        const done = 1 - Math.max(0, timer) / DEFENDERS.bsod.mine!.arm;
        this.dial.lineStyle(9, 0x10151c, 0.85).strokeCircle(0, 0, 13).lineStyle(5, 0x7fc4ff).beginPath();
        this.dial.arc(0, 0, 13, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0.02, done)).strokePath();
      }
    }
  }

  destroy(): void { this.root.destroy(); }
}

export class EnemyView {
  readonly root: Phaser.GameObjects.Container;
  readonly model: Enemy;
  private scene: Phaser.Scene;
  private sprite: Sprite;
  private chute?: Phaser.GameObjects.Image;
  private shadow: Phaser.GameObjects.Image;
  private aura: Phaser.GameObjects.Image;
  private ice: Phaser.GameObjects.Image;
  private bar: HealthBar;
  private skin: string;
  private scale: number;
  private flashT = 0;
  private walk = Math.random();
  private bite = 0;
  private special = 0;
  private hitBack = new Spring(300, 15);
  private squash = new Spring(240, 12);

  constructor(scene: Phaser.Scene, model: Enemy) {
    this.scene = scene;
    this.model = model;
    const { id } = model;
    const top = ENEMY_TOP[id];
    const wide = id === 'boss' ? 3.4 : id === 'bulldozer' ? 1.7 : ENEMIES[id].boss ? 1.25 : 0.9;
    this.skin = id === 'parachute' ? 'ceo' : id;
    this.scale = ENEMY_SIZE[id] / ART[this.skin].ppu;
    this.shadow = scene.add.image(0, 0, 'fx_shadow').setScale(wide, id === 'boss' ? 2.4 : 1);
    this.aura = scene.add.image(0, -top * 0.5, 'fx_dot').setBlendMode(Phaser.BlendModes.ADD).setAlpha(0).setScale(top / 17);
    this.root = scene.add.container(px(model.x), footY(model.lane), [this.shadow, this.aura]);
    this.sprite = new Sprite(scene, this.skin, 'walk');
    this.sprite.addTo(this.root);
    this.ice = scene.add.image(0, 12, 'fx_ice').setOrigin(0.5, 1).setScale(Math.max(0.95, wide * 0.8), 1).setAlpha(0);
    this.bar = new HealthBar(scene, -top - 12, 74, false);
    this.root.add([this.ice, this.bar.g]);
    this.bar.g.setVisible(!ENEMIES[id].boss); // bosses have the big bar
    if (id === 'parachute') {
      this.chute = pose(scene.add.image(0, 0, sheetKey('chute', 0)), 'chute').setScale(150 / ART.chute.ppu);
      this.root.add(this.chute);
    }
    this.root.setDepth(laneDepth(Math.min(4, model.lane + (ENEMIES[id].laneReach ?? 0))) + 3);
    if (id === 'boss') this.root.y = footY(3) + 20;
  }

  get height(): number { return ENEMY_TOP[this.model.id]; }

  private health(): number {
    const { hp, armor, maxHp, maxArmor } = this.model;
    return armor > 0 ? armor / maxArmor : Math.max(0, hp) / maxHp;
  }

  hit(): void { this.flashT = 0.07; this.hitBack.kick(this.model.id === 'boss' ? 25 : 80); }
  loseArmor(): void { this.skin = 'investor'; this.squash.kick(3); }
  land(): void {
    this.squash.kick(-6);
    const c = this.chute;
    if (c) this.scene.tweens.add({ targets: c, y: -500, x: 130, alpha: 0, angle: 25, duration: 800, ease: 'Sine.out', onComplete: () => c.destroy() });
    this.chute = undefined;
  }
  cast(seconds = 1.6): void { this.special = seconds; this.squash.kick(3); }

  /** `ahead` is the time since the last rules step. Drawing that far ahead keeps motion smooth on any screen. */
  update(t: number, dt: number, ahead: number): void {
    const m = this.model;
    const slow = m.slow > 0;
    const rate = slow ? 0.5 : 1;
    this.flashT -= dt;
    this.special -= dt;
    const air = Math.max(0, m.air - ahead);
    const flying = m.air > 0;
    this.root.x = px(m.x - (m.eating || flying ? 0 : m.speed * rate * ahead));
    this.shadow.setAlpha(flying ? 0.35 + 0.65 * (1 - air / 3.5) : m.ghost > 0 ? 0.3 : 1);

    const casting = (this.special > 0 || m.ghost > 0) && hasAnim(this.skin, 'special');
    const worn = this.health() < 0.5 ? '_d' : '';
    if (!m.eating) { this.bite = 0; this.walk += dt * rate * m.speed * STEPS[m.id]; } else this.bite += dt * rate * 1.5;
    if (casting) this.sprite.show(this.skin, 'special', t * 1.2);
    else if (flying) this.sprite.show('ceo', 'air', t * 0.8);
    else if (m.eating && hasAnim(this.skin, 'eat')) this.sprite.show(this.skin, `eat${worn}`, this.bite);
    else this.sprite.show(this.skin, `walk${worn}`, this.walk);

    const img = this.sprite.img;
    const push = this.hitBack.step(dt);
    const sq = this.squash.step(dt);
    const sway = flying ? Math.sin(t * 2.2) * 0.1 : 0;
    // A bite lunges forward with the arms.
    const lunge = m.eating ? -8 * Math.sin(Math.PI * (this.bite % 1)) : 0;
    img.x = approach(img.x - push, lunge, dt, 18) + push;
    img.y = -(air / 3.5) * 900;
    img.rotation = approach(img.rotation, sway + push * 0.004, dt, 18);
    img.setScale(this.scale * (1 - sq), this.scale * (1 + sq));
    if (this.chute) { this.chute.y = img.y - 150; this.chute.x = img.x + Math.sin(sway) * 150; this.chute.rotation = sway; }

    // State colours: white when hit, blue with ice when slowed, a see-through flicker as a hologram.
    if (this.flashT > 0) img.setTint(0xffffff).setTintMode(Phaser.TintModes.FILL);
    else { img.setTintMode(Phaser.TintModes.MULTIPLY); if (slow) img.setTint(SLOW_TINT); else img.clearTint(); }
    img.setAlpha(m.ghost > 0 ? 0.62 + 0.2 * Math.sin(t * 23) : 1);
    this.ice.setAlpha(approach(this.ice.alpha, slow ? 0.95 : 0, dt, 9));
    const color = m.id === 'jensen' ? 0xffd23f : m.id === 'tusk' ? 0xff7a2a : m.id === 'zuck' ? 0x3fa9ff : 0xffe14d;
    this.aura.setTint(color).setAlpha(approach(this.aura.alpha, casting ? 0.4 + 0.15 * Math.sin(t * 12) : 0, dt, 8));
    this.sprite.sync(dt);
    this.bar.update(this.health(), dt, m.armor > 0);
  }

  /** Knocked over, or charred by an explosion. The view removes itself. */
  die(blast: boolean): void {
    const { scene, root } = this;
    this.chute?.destroy();
    this.sprite.hideOld();
    for (const extra of [this.ice, this.bar.g, this.aura]) extra.setVisible(false);
    this.sprite.img.setAlpha(1);
    const { img } = this.sprite;
    if (blast) img.setTint(0x1a1a1f).setTintMode(Phaser.TintModes.FILL); else img.setTintMode(Phaser.TintModes.MULTIPLY).clearTint();
    const gone = () => root.destroy();
    if (ENEMIES[this.model.id].boss || this.model.id === 'bulldozer') {
      // Big ones shudder, sink and fade.
      scene.tweens.add({ targets: root, x: root.x + 7, duration: 45, yoyo: true, repeat: 9 });
      scene.tweens.add({ targets: root, angle: 7, y: root.y + 26, scaleY: 0.86, alpha: { value: 0, delay: 850, duration: 450 }, delay: 350, duration: 700, ease: 'Quad.in', onComplete: () => scene.time.delayedCall(700, gone) });
    } else if (blast) {
      scene.tweens.chain({ targets: root, onComplete: gone, tweens: [
        { scaleX: 1.12, scaleY: 0.9, duration: 90, ease: 'Quad.out' },
        { scaleX: 1, scaleY: 1, duration: 260, ease: 'Back.out' },
        { scaleY: 0.05, scaleX: 1.25, alpha: 0, duration: 320, ease: 'Quad.in' },
      ] });
    } else {
      scene.tweens.chain({ targets: root, onComplete: gone, tweens: [
        { angle: -7, duration: 110, ease: 'Sine.out' },
        { angle: 84, x: root.x + 26, duration: 380, ease: 'Quad.in' },
        { angle: 76, duration: 90, ease: 'Sine.out' },
        { angle: 84, duration: 90, ease: 'Sine.in' },
        { alpha: 0, delay: 180, duration: 300 },
      ] });
    }
  }
}

export const DEFENDER_SCALE = (skin: string): number => DEFENDER_SIZE / ART[skin].ppu;
