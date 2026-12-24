import Phaser from 'phaser';
import { music, sfx, toggleMute } from '../audio.ts';
import { save, store } from '../save.ts';
import { COLS, DEFENDERS, ENEMIES, LANES, LEVELS, MAX_LEVEL, TOUGHER_AFTER } from '../sim/data.ts';
import type { DefenderId, LevelDef } from '../sim/data.ts';
import { ROCKET_TIME, SHOT_SPEED, Sim } from '../sim/sim.ts';
import type { SimEvent, Strike, Volt } from '../sim/sim.ts';
import { body, button, panel, title } from '../ui.ts';
import { ART, pose, sheetKey, still } from './sprites.ts';
import { BOARD, DEFENDER_SCALE, DefenderView, EnemyView, LEVEL_COLORS, skinOf, footY, laneDepth, px } from './views.ts';

const STEP = 1 / 60;
const RAM_X = 392;
const CARD = { x: 292, y: 82, w: 116, h: 136, gap: 9 };
const VOLT_HOME = { x: 72, y: 78 };

type Tool = DefenderId | 'unplug' | 'upgrade';

interface CardView {
  id: DefenderId;
  root: Phaser.GameObjects.Container;
  shade: Phaser.GameObjects.Rectangle;
  dim: Phaser.GameObjects.Rectangle;
  ring: Phaser.GameObjects.Graphics;
  cost: Phaser.GameObjects.Text;
  level: Phaser.GameObjects.Graphics;
  pic: Phaser.GameObjects.Image;
}

function drawRocket(g: Phaser.GameObjects.Graphics): void {
  g.fillStyle(0xffa31a).fillTriangle(-11, 40, 11, 40, 0, 78).fillStyle(0xfff3b0).fillTriangle(-6, 40, 6, 40, 0, 60);
  g.fillStyle(0xc9241b).fillTriangle(-14, 12, -30, 46, -12, 40).fillTriangle(14, 12, 30, 46, 12, 40);
  g.fillStyle(0xd5dde6).fillRoundedRect(-15, -34, 30, 76, 6).fillStyle(0xaab5c2).fillRect(6, -30, 7, 68);
  g.fillStyle(0xe0261c).fillTriangle(-15, -30, 15, -30, 0, -70).fillStyle(0x4fc3ff).fillCircle(0, -10, 7);
}

export class GameScene extends Phaser.Scene {
  private level!: LevelDef;
  private sim!: Sim;
  private defenders = new Map<number, DefenderView>();
  private foes = new Map<number, EnemyView>();
  private shots = new Map<number, Phaser.GameObjects.Image>();
  private volts = new Map<number, Phaser.GameObjects.Container>();
  private shadows: Phaser.GameObjects.Image[] = [];
  private vacuums: Phaser.GameObjects.Image[] = [];
  private ram: Phaser.GameObjects.Image[] = [];
  private marks = new Map<Strike, { ring: Phaser.GameObjects.Graphics; rocket: Phaser.GameObjects.Graphics }>();
  private shout?: Phaser.GameObjects.Text;
  private cards: CardView[] = [];
  private held: Tool | null = null;
  private ghost!: Phaser.GameObjects.Image;
  private cellMark!: Phaser.GameObjects.Graphics;
  private price!: Phaser.GameObjects.Text;
  private voltText!: Phaser.GameObjects.Text;
  private shownVolts = -1;
  private progress!: Phaser.GameObjects.Graphics;
  private waveText!: Phaser.GameObjects.Text;
  private bossBar!: Phaser.GameObjects.Graphics;
  private bossName!: Phaser.GameObjects.Text;
  private hint!: Phaser.GameObjects.Text;
  private hintPanel!: Phaser.GameObjects.Graphics;
  private bits!: Phaser.GameObjects.Particles.ParticleEmitter;
  private glow!: Phaser.GameObjects.Particles.ParticleEmitter;
  private bills!: Phaser.GameObjects.Particles.ParticleEmitter;
  private acc = 0;
  private clock = 0;
  private speed = 1;
  private started = false;
  private paused = false;
  private pauseUi: Phaser.GameObjects.GameObject[] = [];

  constructor() { super('game'); }

  // Phaser reuses the scene object, so everything is reset here rather than in the constructor.
  init(data: { level: LevelDef }): void {
    this.level = data.level;
    this.sim = new Sim(this.level);
    for (const m of [this.defenders, this.foes, this.shots, this.volts, this.marks]) m.clear();
    this.shadows = []; this.vacuums = []; this.ram = []; this.cards = []; this.pauseUi = [];
    this.held = null; this.acc = 0; this.clock = 0; this.speed = 1; this.shownVolts = -1;
    this.started = false; this.paused = false; this.tipped = false; this.shout = undefined;
  }

  create(): void {
    music(this, 'mus_game', 0.2);
    this.add.image(960, 540, 'board');
    this.add.rectangle(960, 80, 1920, 160, 0x19212c);
    this.add.rectangle(960, 161, 1920, 4, 0x536584);
    this.drawBoard();
    this.tweens.timeScale = 1;
    for (let lane = 0; lane < LANES; lane++) {
      const depth = laneDepth(lane);
      this.add.image(RAM_X, footY(lane) - 2, 'fx_shadow').setDisplaySize(150, 34).setDepth(depth);
      this.ram.push(pose(this.add.image(RAM_X, footY(lane), sheetKey('ram', 0)), 'ram').setScale(62 / ART.ram.ppu).setDepth(depth + 1));
      // The dock stays behind when its roomba leaves.
      const home = px(this.sim.vacuums[lane].x), y = footY(lane) - 48;
      pose(this.add.image(home - 6, y - 8, sheetKey('dock', 0)), 'dock').setScale(66 / ART.dock.ppu).setDepth(depth);
      this.shadows.push(this.add.image(home, y + 12, 'fx_shadow').setDisplaySize(112, 46).setDepth(depth));
      this.vacuums.push(pose(this.add.image(home, y, sheetKey('vacuum', 0)), 'vacuum').setScale(66 / ART.vacuum.ppu).setDepth(depth + 1));
    }
    this.bits = this.add.particles(0, 0, 'fx_chip', { speed: { min: 80, max: 320 }, angle: { min: 200, max: 340 }, gravityY: 900, lifespan: 550, scale: { start: 1, end: 0.2 }, rotate: { min: 0, max: 360 }, emitting: false }).setDepth(300);
    this.glow = this.add.particles(0, 0, 'fx_dot', { speed: { min: 20, max: 170 }, lifespan: 380, scale: { start: 1, end: 0 }, blendMode: 'ADD', emitting: false }).setDepth(301);
    this.bills = this.add.particles(0, 0, 'fx_bill', { speed: { min: 120, max: 330 }, angle: { min: 220, max: 320 }, gravityY: 420, lifespan: 1100, rotate: { start: 0, end: 540 }, alpha: { start: 1, end: 0, ease: 'Expo.in' }, emitting: false }).setDepth(302);
    this.createHud();
    this.createInput();
    this.intro();
  }

  // ---------- Setup ----------

  private drawBoard(): void {
    this.cellMark = this.add.graphics().setDepth(90);
    this.ghost = this.add.image(0, 0, sheetKey('psu', 0)).setAlpha(0.6).setVisible(false).setDepth(290);
    this.price = title(this, 0, 0, '', 34).setDepth(330).setVisible(false);
  }

  private createHud(): void {
    const top = 400;
    const width = 222 + this.level.cards.length * (CARD.w + CARD.gap) + 8;
    panel(this, 10 + width / 2, CARD.y, width, 160, 0x232c39, 0x5b6d85).setDepth(top);
    still(this, VOLT_HOME.x, VOLT_HOME.y, 'volt', 92).setDepth(top + 1);
    this.voltText = title(this, 174, 80, '0', 46, '#ffe14d').setDepth(top + 1);

    this.level.cards.forEach((id, i) => {
      const root = this.add.container(CARD.x + i * (CARD.w + CARD.gap), CARD.y).setDepth(top + 1);
      const back = this.add.graphics().fillStyle(0xdfe7ef).fillRoundedRect(-CARD.w / 2, -CARD.h / 2, CARD.w, CARD.h, 12)
        .fillStyle(0x9fd8b4).fillRoundedRect(-CARD.w / 2 + 6, -CARD.h / 2 + 6, CARD.w - 12, CARD.h - 40, 8);
      const pic = still(this, 0, -15, id, 88);
      pic.setScale(Math.min(94 / pic.height, 100 / pic.width));
      const cost = this.add.text(0, 50, String(DEFENDERS[id].cost), { fontFamily: '"Lilita One"', fontSize: 28, color: '#1a222d' }).setOrigin(0.5);
      const key = this.add.text(-CARD.w / 2 + 12, -CARD.h / 2 + 8, String(i + 1), { fontFamily: 'Nunito', fontStyle: '800', fontSize: 17, color: '#1c4a30' });
      const dim = this.add.rectangle(0, 0, CARD.w, CARD.h, 0x0c0f14, 0.45).setRounded(12);
      const shade = this.add.rectangle(0, -CARD.h / 2, CARD.w, CARD.h, 0x0c0f14, 0.55).setOrigin(0.5, 0);
      const ring = this.add.graphics().lineStyle(6, 0xffe14d).strokeRoundedRect(-CARD.w / 2, -CARD.h / 2, CARD.w, CARD.h, 12).setVisible(false);
      const level = this.add.graphics({ x: CARD.w / 2 - 14, y: -CARD.h / 2 + 14 });
      root.add([back, pic, cost, key, dim, shade, ring, level]);
      root.setSize(CARD.w, CARD.h).setInteractive({ useHandCursor: true });
      root.on('pointerdown', (_p: unknown, _x: unknown, _y: unknown, ev: Phaser.Types.Input.EventData) => { ev.stopPropagation(); if (this.held === 'upgrade') this.upgradeCard(id); else this.hold(id); });
      root.on('pointerover', () => this.tip(this.held === 'upgrade' ? this.cardUpgradeText(id) : `${DEFENDERS[id].name}: ${DEFENDERS[id].blurb}`));
      root.on('pointerout', () => this.tip(''));
      this.cards.push({ id, root, shade, dim, ring, cost, level, pic });
    });

    const upgrade = this.add.container(1304, CARD.y, [panel(this, 0, 0, 104, 130, 0x232c39, 0x5b6d85), this.add.image(0, 0, 'fx_up')]).setDepth(top);
    upgrade.setSize(104, 130).setInteractive({ useHandCursor: true });
    upgrade.on('pointerdown', (_p: unknown, _x: unknown, _y: unknown, ev: Phaser.Types.Input.EventData) => { ev.stopPropagation(); this.hold('upgrade'); });
    upgrade.on('pointerover', () => this.tip('Upgrade: makes a component on the lawn stronger and repairs it (E). Energy Drinks are upgraded on their card.')).on('pointerout', () => this.tip(''));

    const unplug = this.add.container(1416, CARD.y, [panel(this, 0, 0, 104, 130, 0x232c39, 0x5b6d85), still(this, 0, 0, 'plug', 88)]).setDepth(top);
    unplug.setSize(104, 130).setInteractive({ useHandCursor: true });
    unplug.on('pointerdown', (_p: unknown, _x: unknown, _y: unknown, ev: Phaser.Types.Input.EventData) => { ev.stopPropagation(); this.hold('unplug'); });
    unplug.on('pointerover', () => this.tip('Unplug: removes a component to free its slot (U)')).on('pointerout', () => this.tip(''));

    const fast = button(this, 1545, CARD.y, 120, 80, '1x', () => {
      this.speed = this.speed === 1 ? 2 : 1;
      this.tweens.timeScale = this.speed;
      (fast.getData('label') as Phaser.GameObjects.Text).setText(`${this.speed}x`);
    }, 0x3b6fd1, 38).setDepth(top);
    const sound = button(this, 1680, CARD.y, 120, 80, save.muted ? 'MUTED' : 'SOUND', () => {
      (sound.getData('label') as Phaser.GameObjects.Text).setText(toggleMute(this) ? 'MUTED' : 'SOUND');
    }, 0x3d4b5f, 26).setDepth(top);
    button(this, 1820, CARD.y, 130, 80, 'PAUSE', () => this.setPaused(!this.paused), 0x3d4b5f, 30).setDepth(top);

    this.waveText = title(this, 1640, 1050, '', 28).setDepth(top);
    this.progress = this.add.graphics().setDepth(top);
    this.bossBar = this.add.graphics().setDepth(top);
    this.bossName = title(this, 700, 1026, '', 30, '#ff8b6b').setDepth(top + 1);
    this.hintPanel = this.add.graphics().setDepth(top);
    this.hint = body(this, 960, 183, '', 24, 1300).setDepth(top + 1);
  }

  private createInput(): void {
    this.input.on('pointermove', () => this.moved());
    this.input.on('pointerdown', (p: Phaser.Input.Pointer) => {
      if (p.rightButtonDown()) return this.drop();
      this.moved();
      if (this.held) this.use();
    });
    const kb = this.input.keyboard;
    kb?.on('keydown', (e: KeyboardEvent) => {
      const card = this.level.cards[Number(e.key) - 1];
      if (card) this.hold(card);
      else if (e.key === 'u' || e.key === 'U') this.hold('unplug');
      else if (e.key === 'e' || e.key === 'E') this.hold('upgrade');
      else if (e.key === 'Escape') { if (this.held) this.drop(); else this.setPaused(!this.paused); }
      else if (e.key === 'p' || e.key === 'P') this.setPaused(!this.paused);
    });
    const hide = () => { if (this.started && !this.sim.over) this.setPaused(true); };
    this.game.events.on(Phaser.Core.Events.HIDDEN, hide);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => this.game.events.off(Phaser.Core.Events.HIDDEN, hide));
  }

  private intro(): void {
    const name = title(this, 960, 470, this.level.name, 110, '#ffd23f').setDepth(500).setScale(0);
    const text = body(this, 960, 570, this.level.intro, 38, 1200).setDepth(500).setAlpha(0).setStroke('#12161d', 8);
    this.tweens.add({ targets: name, scale: 1, duration: 450, ease: 'Back.out' });
    this.tweens.add({ targets: text, alpha: 1, delay: 300, duration: 300 });
    this.time.delayedCall(1500, () => sfx(this, 'vo_ready', 0.9));
    this.time.delayedCall(3200, () => {
      this.started = true;
      this.tweens.add({ targets: [name, text], alpha: 0, duration: 300, onComplete: () => { name.destroy(); text.destroy(); } });
    });
  }

  // ---------- Player input ----------

  private hold(what: Tool): void {
    if (this.sim.over || this.paused) return;
    if (this.held === what) return this.drop();
    if (what !== 'unplug' && what !== 'upgrade' && !this.sim.canAfford(what)) {
      sfx(this, 'unplug', 0.3);
      const card = this.cards.find((c) => c.id === what)!;
      this.tweens.add({ targets: card.root, angle: { from: -4, to: 4 }, duration: 50, yoyo: true, repeat: 2, onComplete: () => card.root.setAngle(0) });
      return;
    }
    this.held = what;
    if (what === 'upgrade') this.ghost.setTexture('fx_up').setOrigin(0.5, 1).setScale(0.8);
    else {
      const skin = what === 'unplug' ? 'plug' : skinOf(what, what === 'energy' ? this.sim.energyLevel : 1);
      pose(this.ghost, skin).setScale(what === 'unplug' ? 90 / ART.plug.h : DEFENDER_SCALE(skin));
      if (what === 'unplug') this.ghost.setOrigin(0.5, 1);
    }
    this.moved();
  }

  private drop(): void {
    if (this.held === 'upgrade') this.tip('');
    this.held = null;
    this.moved();
  }

  private cardUpgradeText(id: DefenderId): string {
    if (id !== 'energy') return `Click a ${DEFENDERS[id].name} on the lawn to upgrade it.`;
    const level = this.sim.energyLevel, cost = this.sim.upgradeCost(id, level);
    return cost === null ? 'Energy Drink: highest level' : `Energy Drink level ${level + 1}: ${DEFENDERS[id].upgrades[level - 1].text} (${cost} volts)`;
  }

  private upgradeCard(id: DefenderId): void {
    if (id !== 'energy' || !this.sim.upgradeEnergy()) sfx(this, 'unplug', 0.3);
    this.tip(this.cardUpgradeText(id));
  }

  /** Marks everything that can be upgraded now, and shows price and effect for the one under the pointer. */
  private showUpgrades(at: { lane: number; col: number } | null): void {
    const s = this.sim;
    for (const d of s.defenders) {
      const cost = s.upgradeCost(d.id, d.level);
      if (cost !== null && cost <= s.volts && !DEFENDERS[d.id].bomb) this.cellMark.fillStyle(LEVEL_COLORS[d.level + 1], 0.22).fillRoundedRect(px(d.col) + 5, BOARD.y + d.lane * BOARD.ch + 5, BOARD.cw - 10, BOARD.ch - 10, 14);
    }
    const p = this.input.activePointer;
    this.ghost.setPosition(p.worldX + 34, p.worldY + 20);
    const d = at && s.at(at.lane, at.col);
    if (!at) return;
    if (!d || DEFENDERS[d.id].bomb) { this.tip('Click a component to upgrade it. Right-click or Esc when you are done.'); return; }
    const cost = s.upgradeCost(d.id, d.level), { name, upgrades } = DEFENDERS[d.id];
    const ok = cost !== null && cost <= s.volts;
    this.tip(cost === null ? `${name}: highest level` : `${name} level ${d.level + 1}: ${upgrades[d.level - 1].text}. Also repairs it.`);
    this.price.setText(cost === null ? 'MAX' : String(cost)).setColor(ok ? '#ffe14d' : cost === null ? '#ffc933' : '#ff7a6b').setPosition(px(d.col + 0.5), footY(d.lane) - 150).setVisible(true);
    this.cellMark.lineStyle(5, ok ? 0xb9ff8a : 0xff6b5e).strokeRoundedRect(px(d.col) + 5, BOARD.y + d.lane * BOARD.ch + 5, BOARD.cw - 10, BOARD.ch - 10, 14);
  }

  private cell(): { lane: number; col: number } | null {
    const p = this.input.activePointer;
    const col = Math.floor((p.worldX - BOARD.x) / BOARD.cw);
    const lane = Math.floor((p.worldY - BOARD.y) / BOARD.ch);
    return col >= 0 && col < COLS && lane >= 0 && lane < LANES ? { lane, col } : null;
  }

  private moved(): void {
    if (this.paused) return;
    const p = this.input.activePointer;
    // Volts are collected by touching them. No clicking required.
    for (const [uid, c] of this.volts) if (Phaser.Math.Distance.Between(c.x, c.y, p.worldX, p.worldY) < 62) this.sim.collect(uid);

    this.cellMark.clear();
    this.price.setVisible(false);
    const at = this.cell();
    this.ghost.setVisible(!!this.held);
    this.cards.forEach((c) => c.ring.setVisible(this.held === c.id));
    if (!this.held) return;
    if (this.held === 'upgrade') return this.showUpgrades(at);
    if (!at) { this.ghost.setPosition(p.worldX, p.worldY + 50); return; }
    const used = !!this.sim.at(at.lane, at.col);
    const ok = this.held === 'unplug' ? used : !used;
    this.ghost.setPosition(px(at.col + 0.5), footY(at.lane));
    this.cellMark.fillStyle(0xffffff, 0.08).fillRect(BOARD.x, BOARD.y + at.lane * BOARD.ch, BOARD.cw * COLS, BOARD.ch).fillRect(px(at.col), BOARD.y, BOARD.cw, BOARD.ch * LANES);
    this.cellMark.fillStyle(ok ? 0xb9ff8a : 0xff6b5e, 0.35).fillRect(px(at.col), BOARD.y + at.lane * BOARD.ch, BOARD.cw, BOARD.ch);
  }

  private use(): void {
    const at = this.cell();
    if (!at) return this.drop();
    if (this.held === 'upgrade') { // stays in hand, so several can be upgraded in a row
      if (!this.sim.upgrade(at.lane, at.col) && this.sim.at(at.lane, at.col)) sfx(this, 'unplug', 0.3);
      return this.moved();
    }
    const done = this.held === 'unplug' ? this.sim.remove(at.lane, at.col) : this.sim.place(this.held as DefenderId, at.lane, at.col);
    if (done) this.drop();
  }

  private setPaused(on: boolean): void {
    if (this.sim.over || !this.started || on === this.paused) return;
    this.drop(); // before pausing, because moved() ignores input while paused
    this.paused = on;
    this.pauseUi.forEach((o) => o.destroy());
    this.pauseUi = [];
    if (!on) return;
    this.pauseUi = [
      this.add.rectangle(960, 540, 1920, 1080, 0x0a0d13, 0.65).setInteractive().setDepth(600),
      title(this, 960, 340, 'AFK', 120).setDepth(601),
      button(this, 960, 520, 380, 96, 'RESUME', () => this.setPaused(false)).setDepth(601),
      button(this, 960, 640, 380, 96, 'RESTART', () => this.scene.restart({ level: this.level }), 0x3b6fd1).setDepth(601),
      button(this, 960, 760, 380, 96, 'QUIT', () => this.scene.start('menu', { levels: true }), 0x9c3b3b).setDepth(601),
    ];
  }

  // ---------- Loop ----------

  override update(_time: number, deltaMs: number): void {
    const dt = Math.min(deltaMs / 1000, 0.1);
    if (this.started && !this.paused) {
      this.acc += dt * this.speed;
      while (this.acc >= STEP) {
        this.acc -= STEP;
        for (const e of this.sim.step(STEP)) this.react(e);
      }
    }
    if (!this.paused) this.draw(dt * this.speed);
    if (this.held === 'upgrade') this.moved(); // volts change while the pointer is still
    this.updateHud();
  }

  private draw(dt: number): void {
    this.clock += dt;
    for (const v of this.defenders.values()) v.update(this.clock, dt);
    for (const v of this.foes.values()) v.update(this.clock, dt, this.acc);
    const alive = new Set<number>();
    for (const s of this.sim.shots) {
      alive.add(s.uid);
      const img = this.shots.get(s.uid);
      if (!img) continue;
      img.x = px(s.x + SHOT_SPEED * this.acc);
      // Keycaps start at the keyboard and curve into the neighbouring lanes.
      img.y += (footY(s.lane) - 74 - img.y) * Math.min(1, dt * 9);
      img.rotation += dt * (s.kind === 'keycap' ? 12 : 3);
    }
    for (const [uid, img] of this.shots) if (!alive.has(uid)) { img.destroy(); this.shots.delete(uid); }
    this.sim.vacuums.forEach((v, i) => {
      const img = this.vacuums[i].setVisible(v.state !== 'gone');
      this.shadows[i].setVisible(v.state !== 'gone');
      if (v.state === 'gone') return;
      const on = v.state === 'running';
      img.x = this.shadows[i].x = px(v.x);
      img.y = this.shadows[i].y - 12 + (on ? Math.sin(this.clock * 50) * 1.5 : 0);
      pose(img, 'vacuum', on ? 'act' : 'idle', this.clock * (on ? 2.5 : 0.35) + i * 0.2);
      if (on) this.glow.setParticleTint(0xff6a4a).emitParticleAt(img.x - 40, img.y + 6, 1);
    });
    // RAM glows calmly and panics when somebody gets close.
    this.ram.forEach((img, i) => {
      const scared = this.sim.enemies.some((e) => e.air <= 0 && e.x < 2.2 && Math.abs(e.lane - i) <= (ENEMIES[e.id].laneReach ?? 0));
      pose(img, 'ram', scared ? 'act' : 'idle', this.clock * (scared ? 1.4 : 0.35) + i * 0.13);
    });
    for (const [s, { ring: g, rocket }] of this.marks) {
      // The rocket follows the rules clock, so it hits exactly when the damage does, even after a pause.
      const fall = Phaser.Math.Clamp(1 - s.left / 0.7, 0, 1);
      rocket.setVisible(fall > 0).setY(-160 + (footY(s.lane) + 100) * fall * fall);
      const left = Math.max(0, s.left / ROCKET_TIME), r = 34 + 46 * left, flash = Math.sin(this.clock * (10 + 22 * (1 - left))) > 0;
      g.clear().fillStyle(0xff2a1a, flash ? 0.34 : 0.16).fillEllipse(0, 0, 116, 60).lineStyle(6, 0xff3b26).strokeEllipse(0, 0, r * 2, r).lineStyle(4, 0xffffff, 0.9).lineBetween(-24, 0, 24, 0).lineBetween(0, -13, 0, 13);
    }
  }

  private updateHud(): void {
    const s = this.sim;
    if (this.shownVolts !== s.volts) { this.shownVolts = s.volts; this.voltText.setText(String(s.volts)).setFontSize(s.volts > 9999 ? 34 : 46); }
    for (const c of this.cards) {
      const cost = s.cost(c.id);
      c.dim.setVisible(s.volts < cost || s.cooldown[c.id] > 0);
      c.shade.setDisplaySize(CARD.w, Math.max(0.01, CARD.h * (s.cooldown[c.id] / DEFENDERS[c.id].recharge)));
      if (c.cost.text !== String(cost)) c.cost.setText(String(cost)).setColor(cost > DEFENDERS[c.id].cost ? '#d02b2b' : '#1a222d');
    }
    const g = this.progress.clear();
    if (this.level.endless) this.waveText.setText(`Wave ${s.wave}`).setPosition(1640, 1042);
    else {
      const x = 1440, y = 1032, w = 400;
      g.fillStyle(0x12161d, 0.9).fillRoundedRect(x - 5, y - 5, w + 10, 32, 14).fillStyle(0x39d353).fillRoundedRect(x, y, Math.max(20, w * s.progress), 22, 10);
      for (const b of this.level.bigWaves) {
        const fx = x + (w * (b + 1)) / this.level.waves - 6;
        g.fillStyle(0xe8edf4).fillRect(fx, y - 20, 4, 40).fillStyle(s.wave > b ? 0x8a93a0 : 0xff4d4d).fillTriangle(fx + 4, y - 20, fx + 30, y - 10, fx + 4, y);
      }
    }
    const boss = s.enemies.find((e) => ENEMIES[e.id].boss);
    this.bossBar.clear();
    this.bossName.setText(boss ? ENEMIES[boss.id].name : '');
    if (boss) {
      this.bossBar.fillStyle(0x12161d, 0.9).fillRoundedRect(395, 1040, 610, 30, 12).fillStyle(0xff4d3a).fillRoundedRect(400, 1045, Math.max(14, (600 * boss.hp) / ENEMIES[boss.id].hp), 20, 8);
    }
    if (this.level.id === 1 && !this.tipped) this.tutorial();
  }

  private tipped = false;
  private tip(text: string): void {
    this.tipped = text !== '';
    this.setHint(text);
  }

  private setHint(text: string): void {
    if (this.hint.text === text) return;
    this.hint.setText(text);
    this.hintPanel.clear();
    if (text) this.hintPanel.fillStyle(0x12161d, 0.85).fillRoundedRect(960 - this.hint.width / 2 - 20, 163, this.hint.width + 40, 42, 14);
  }

  private tutorial(): void {
    const s = this.sim;
    const n = (id: DefenderId) => s.defenders.filter((d) => d.id === id).length;
    let text = '';
    if (!this.started || s.over) text = '';
    else if (this.held === 'psu') text = 'Place it near the left. Power Buddies want to live far away from capitalism.';
    else if (this.held === 'mouse') text = 'Place it in the row the millionaires walk along. It only shoots its own row.';
    else if (!n('psu')) text = 'Click the Power Buddy card. It makes volts, and volts buy everything else.';
    else if (!n('mouse')) text = s.volts >= 100 ? 'Now a Mouse-keteer. It shoots whoever walks down its row.' : 'Move the pointer over the glowing volts to collect them.';
    else if (n('psu') < 4) text = 'More Power Buddies means more volts. Try to get at least four.';
    this.setHint(text);
  }

  // ---------- Reactions to simulation events ----------

  private react(e: SimEvent): void {
    switch (e.t) {
      case 'placed':
        this.defenders.set(e.d.uid, new DefenderView(this, e.d));
        this.bits.setParticleTint(0x8a6a3f).emitParticleAt(px(e.d.col + 0.5), footY(e.d.lane), 7);
        sfx(this, 'place', 0.6);
        break;
      case 'removed': case 'defenderDead': {
        const v = this.defenders.get(e.d.uid);
        if (v) this.bits.setParticleTint(e.t === 'removed' ? 0xffe14d : 0x5b6572).emitParticleAt(v.root.x, v.root.y - 50, 14);
        v?.destroy();
        this.defenders.delete(e.d.uid);
        if (e.t === 'removed') sfx(this, 'unplug', 0.5);
        break;
      }
      case 'upgraded':
        if (e.d) {
          this.defenders.get(e.d.uid)?.upgrade();
          this.glow.setParticleTint(LEVEL_COLORS[e.d.level]).emitParticleAt(px(e.d.col + 0.5), footY(e.d.lane) - 60, 26);
        } else {
          const { level, pic } = this.cards.find((c) => c.id === e.id)!;
          pose(pic, skinOf(e.id, this.sim.energyLevel)).setOrigin(0.5).setScale(Math.min(94 / pic.height, 100 / pic.width));
          level.clear().fillStyle(LEVEL_COLORS[this.sim.energyLevel]).fillCircle(0, 0, 15).lineStyle(4, 0x10151c);
          for (let i = 0; i < this.sim.energyLevel - 1; i++) level.beginPath().moveTo(-7, 5 - i * 7).lineTo(0, -1 - i * 7).lineTo(7, 5 - i * 7).strokePath();
        }
        sfx(this, 'volt', 0.6, 0);
        break;
      case 'armed': this.glow.setParticleTint(0x4aa3ff).emitParticleAt(px(e.d.col + 0.5), footY(e.d.lane) - 40, 12); break;
      case 'fire':
        this.defenders.get(e.d.uid)?.fire();
        for (const s of e.shots) {
          const key = s.kind;
          this.shots.set(s.uid, still(this, px(s.x), footY(e.d.lane) - 74, key, 42 + (e.d.level - 1) * 12).setDepth(laneDepth(s.lane) + 5));
        }
        sfx(this, 'shoot', 0.28, 70);
        break;
      case 'beam': this.beam(e.d.uid, e.d.lane, e.d.col, e.d.level); break;
      case 'hit': {
        this.foes.get(e.e.uid)?.hit();
        if (e.kind === 'blast') break;
        const color = e.armor ? 0xffd23f : { click: 0x7dff6b, coolant: 0x7fe3ff, keycap: 0xff7ad9, beam: 0xff9a3d }[e.kind];
        this.glow.setParticleTint(color).emitParticleAt(px(e.x) - 25, footY(e.e.lane) - 78 + Phaser.Math.Between(-12, 12), 5);
        sfx(this, e.armor ? 'clank' : e.kind === 'coolant' ? 'splash' : 'hit', e.armor ? 0.22 : 0.3, 80);
        break;
      }
      case 'armorOff':
        this.foes.get(e.e.uid)?.loseArmor();
        this.bits.setParticleTint(e.e.id === 'vault' ? 0xb8c4d0 : 0xffd23f).emitParticleAt(px(e.e.x), footY(e.e.lane) - 130, 18);
        sfx(this, 'clank', 0.6, 0);
        break;
      case 'spawn':
        this.foes.set(e.e.uid, new EnemyView(this, e.e));
        break;
      case 'land': this.foes.get(e.e.uid)?.land(); sfx(this, 'crush', 0.25); break;
      case 'bite': this.defenders.get(e.d.uid)?.hurt(); sfx(this, 'chomp', 0.35, 180); break;
      case 'crush': sfx(this, 'crush', 0.6); this.cameras.main.shake(160, 0.004); break;
      case 'enemyDead': {
        this.foes.get(e.e.uid)?.die(e.blast);
        this.foes.delete(e.e.uid);
        const boss = ENEMIES[e.e.id].boss;
        this.bills.emitParticleAt(px(e.e.x), footY(e.e.lane) - 90, boss ? 70 : 6);
        if (boss) { this.cameras.main.shake(900, 0.012); sfx(this, 'boom', 0.9); music(this, 'mus_game', 0.2); }
        break;
      }
      case 'blast': this.blast(e.lane, e.col, e.id, e.level); break;
      case 'volt': this.addVolt(e.v, e.from ? this.defenders.get(e.from.uid) : undefined); break;
      case 'voltGone': this.removeVolt(e.v, e.collected); break;
      case 'waveWarning':
        this.banner(e.final ? 'FINAL FUNDING ROUND!' : 'HOSTILE TAKEOVER!', '#ff5a4d');
        sfx(this, 'alarm', 0.4);
        this.time.delayedCall(900, () => sfx(this, e.final ? 'vo_final' : 'vo_wave', 1));
        break;
      case 'wave':
        if (this.level.endless && e.number > save.bestWave) store({ bestWave: e.number });
        if (this.level.endless && e.number === TOUGHER_AFTER + 1) this.banner('VALUATIONS ARE UP! Enemies get tougher every wave', '#ff9a3d', 64);
        break;
      case 'boss': music(this, 'mus_boss', 0.24); this.time.delayedCall(600, () => { this.banner(`${ENEMIES[e.id].name.toUpperCase()} HAS ENTERED THE CHAT`, '#ff9a3d', 80); if (e.id === 'boss') sfx(this, 'vo_boss', 1); }); break;
      case 'priceHike': this.foes.get(e.e.uid)?.cast(); this.banner('MSRP HIKE! Everything costs 50% more', '#ffd23f', 64); sfx(this, 'alarm', 0.3); break;
      case 'hologram': this.foes.get(e.e.uid)?.cast(0.4); this.banner('METAVERSE MODE! Nothing can touch him', '#7fd4ff', 64); sfx(this, 'laser', 0.4); break;
      case 'launch': this.launch(e.e.uid, e.s); break;
      case 'strike': this.strike(e.s); break;
      case 'drain':
        this.foes.get(e.e.uid)?.cast();
        this.banner(`TRAINING A BIGGER MODEL  -${e.amount} volts`, '#7fd4ff', 64);
        for (let i = 0; i < 5; i++) this.fly(VOLT_HOME.x, VOLT_HOME.y, px(e.e.x) - 100, footY(2) - 120, i * 90);
        sfx(this, 'laser', 0.4);
        break;
      case 'vacuum':
        sfx(this, 'vacuum', 0.7);
        break;
      case 'win': this.win(); break;
      case 'lose': this.lose(e.e.lane, e.e.uid); break;
    }
  }

  private beam(uid: number, lane: number, col: number, level: number): void {
    this.defenders.get(uid)?.fire();
    // The upgraded cards hold their guns lower and further out.
    const x = px(col + 0.5) + (level > 1 ? 74 : 44), y = footY(lane) - (level > 1 ? 68 : 82), end = px(COLS) + 160;
    for (const [w, color, alpha] of [[30, 0xff5a1f, 0.45], [14, 0xffb347, 0.9], [5, 0xffffff, 1]] as const) {
      const r = this.add.rectangle(x, y, end - x, w * (0.6 + level * 0.4), color, alpha).setOrigin(0, 0.5).setBlendMode(Phaser.BlendModes.ADD).setDepth(laneDepth(lane) + 6);
      this.tweens.add({ targets: r, scaleY: 0, alpha: 0, duration: 260, ease: 'Quad.in', onComplete: () => r.destroy() });
    }
    sfx(this, 'laser', 0.3, 120);
  }

  /** Elon Tusk fires at a cell. The mark shows where it lands, so there is time to move or shield. */
  private launch(uid: number, s: Strike): void {
    const foe = this.foes.get(uid);
    foe?.cast();
    this.banner('RAPID UNSCHEDULED DELIVERY!', '#ff9a3d', 64);
    sfx(this, 'alarm', 0.35);
    const rocket = this.add.graphics({ x: px(s.col + 0.5), y: -160 }).setDepth(315).setAngle(180);
    drawRocket(rocket);
    this.marks.set(s, { ring: this.add.graphics({ x: px(s.col + 0.5), y: footY(s.lane) - 6 }).setDepth(laneDepth(s.lane)), rocket });
    const x = foe?.root.x ?? 1700, y = (foe?.root.y ?? 600) - 180;
    const up = this.add.graphics({ x, y }).setDepth(315);
    drawRocket(up);
    this.tweens.add({ targets: up, y: -200, duration: 900, ease: 'Quad.in', onUpdate: () => this.glow.setParticleTint(0xffa040).emitParticleAt(up.x, up.y + 50, 2), onComplete: () => up.destroy() });
  }

  private strike(s: Strike): void {
    const mark = this.marks.get(s);
    mark?.ring.destroy();
    mark?.rocket.destroy();
    this.marks.delete(s);
    const x = px(s.col + 0.5), y = footY(s.lane) - 40;
    const ring = this.add.circle(x, y, 130, 0xff7a2a, 0.65).setBlendMode(Phaser.BlendModes.ADD).setScale(0.1).setDepth(310);
    this.tweens.add({ targets: ring, scale: 1, alpha: 0, duration: 420, ease: 'Quad.out', onComplete: () => ring.destroy() });
    this.glow.setParticleTint(0xffa040).emitParticleAt(x, y, 40);
    this.bits.setParticleTint(0x5b6572).emitParticleAt(x, y, 20);
    this.cameras.main.shake(260, 0.008);
    sfx(this, 'boom', 0.6);
  }

  private blast(lane: number, col: number, id: DefenderId, level: number): void {
    const x = px(col + 0.5), y = footY(lane) - 60;
    const blue = id === 'bsod';
    const color = blue ? 0x3d8bff : 0x9dff3d;
    const size = blue ? 150 : level === MAX_LEVEL ? 420 : 270;
    const ring = this.add.circle(x, y, size, color, 0.55).setBlendMode(Phaser.BlendModes.ADD).setScale(0.1).setDepth(310);
    this.tweens.add({ targets: ring, scale: 1, alpha: 0, duration: 420, ease: 'Quad.out', onComplete: () => ring.destroy() });
    this.glow.setParticleTint(color).emitParticleAt(x, y, 40);
    this.bits.setParticleTint(color).emitParticleAt(x, y, 26);
    const word = title(this, x, y - 60, blue ? ':(' : 'CAFFEINE!', blue ? 90 : 74, blue ? '#9cc7ff' : '#d4ff7a').setDepth(320).setScale(0.3);
    this.tweens.add({ targets: word, scale: 1, duration: 200, ease: 'Back.out' });
    this.tweens.add({ targets: word, alpha: 0, y: y - 120, delay: 550, duration: 300, onComplete: () => word.destroy() });
    this.cameras.main.shake(260, blue ? 0.006 : 0.01);
    sfx(this, blue ? 'bsod' : 'boom', 0.7);
  }

  private addVolt(v: Volt, from?: DefenderView): void {
    const x = px(v.x), y = BOARD.y + v.lane * BOARD.ch;
    const halo = this.add.image(0, 0, 'fx_dot').setScale(3.4).setTint(0xffe14d).setBlendMode(Phaser.BlendModes.ADD).setAlpha(0.5);
    const c = this.add.container(from?.root.x ?? x, from ? from.root.y - 70 : -60, [halo, still(this, 0, 0, 'volt', 74)]).setDepth(350);
    this.volts.set(v.uid, c);
    if (from) {
      this.tweens.add({ targets: c, x, duration: 500 });
      this.tweens.add({ targets: c, y: c.y - 60, duration: 200, ease: 'Quad.out', onComplete: () => this.tweens.add({ targets: c, y, duration: 300, ease: 'Bounce.out' }) });
    } else this.tweens.add({ targets: c, y, duration: 3500 + y * 2 });
    this.tweens.add({ targets: halo, scale: 4.2, duration: 700, yoyo: true, repeat: -1 });
  }

  private removeVolt(v: Volt, collected: boolean): void {
    const c = this.volts.get(v.uid);
    this.volts.delete(v.uid);
    if (!c) return;
    this.tweens.killTweensOf([c, ...c.list]);
    if (collected) sfx(this, 'volt', 0.35, 40);
    this.tweens.add({
      targets: c, ...(collected ? { x: VOLT_HOME.x, y: VOLT_HOME.y, scale: 0.7 } : { alpha: 0 }), duration: collected ? 380 : 500, ease: 'Quad.in',
      onComplete: () => { c.destroy(); if (collected) this.tweens.add({ targets: this.voltText, scale: { from: 1.25, to: 1 }, duration: 140 }); },
    });
  }

  private fly(x: number, y: number, tx: number, ty: number, delay: number): void {
    const img = still(this, x, y, 'volt', 50).setDepth(450);
    this.tweens.add({ targets: img, x: tx, y: ty, delay, duration: 600, ease: 'Quad.in', onComplete: () => img.destroy() });
  }

  private banner(text: string, color: string, size = 100): void {
    if (this.shout) { this.tweens.killTweensOf(this.shout); this.shout.destroy(); } // one message at a time
    const t = this.shout = title(this, 960, 480, text, size, color).setDepth(480).setScale(2.2).setAlpha(0);
    this.tweens.add({ targets: t, scale: 1, alpha: 1, duration: 260, ease: 'Quad.in' });
    this.tweens.add({ targets: t, alpha: 0, delay: 2000, duration: 400, onComplete: () => { t.destroy(); if (this.shout === t) this.shout = undefined; } });
  }

  // ---------- End of level ----------

  private win(): void {
    this.drop();
    music(this, null);
    sfx(this, 'jin_win', 0.6);
    this.time.delayedCall(1200, () => sfx(this, 'vo_win', 1));
    const first = save.level <= this.level.id;
    if (first) store({ level: Math.min(LEVELS.length, this.level.id + 1) });
    this.time.delayedCall(1300, () => {
      this.add.rectangle(960, 540, 1920, 1080, 0x0a0d13, 0.72).setInteractive().setDepth(600);
      const next = LEVELS.find((l) => l.id === this.level.id + 1);
      const card = this.level.unlock;
      title(this, 960, 170, card ? 'NEW HARDWARE!' : 'YOUR RAM IS SAFE', 100, '#7dff6b').setDepth(601);
      const key = card ?? 'ram';
      const size = key === 'ram' ? 170 : 330;
      const pic = still(this, 960, 460, key, size).setScale(0).setDepth(602);
      const shine = this.add.image(960, 460, 'fx_dot').setScale(22).setTint(0xffe14d).setAlpha(0.35).setBlendMode(Phaser.BlendModes.ADD).setDepth(601);
      this.tweens.add({ targets: shine, scale: 26, duration: 900, yoyo: true, repeat: -1 });
      this.tweens.add({ targets: pic, scale: size / ART[key].h, duration: 500, ease: 'Back.out' });
      title(this, 960, 700, card ? DEFENDERS[card].name : 'The bubble has burst. For now.', 60, '#ffd23f').setDepth(601);
      body(this, 960, 770, card ? DEFENDERS[card].blurb : 'Endless mode is unlocked. The line must go up.', 32).setDepth(601);
      if (next) button(this, 960, 890, 420, 104, 'NEXT LEVEL', () => this.scene.start('game', { level: next }), 0x2fa84f, 48).setDepth(601);
      button(this, 960, 1000, 260, 68, 'MENU', () => this.scene.start('menu', { levels: true }), 0x3d4b5f, 32).setDepth(601);
    });
  }

  private lose(lane: number, uid: number): void {
    this.drop();
    music(this, null);
    sfx(this, 'jin_lose', 0.6);
    // The thief walks off with the stick from the lane that fell.
    const thief = this.foes.get(uid);
    this.foes.delete(uid);
    const stick = this.ram[lane];
    if (thief) this.tweens.add({ targets: [thief.root, stick], x: '-=460', duration: 2200, delay: 200 });
    this.tweens.add({ targets: stick, y: stick.y - 90, duration: 250 });
    this.time.delayedCall(900, () => sfx(this, 'vo_lose', 1));
    this.time.delayedCall(2200, () => {
      this.add.rectangle(960, 540, 1920, 1080, 0x2a0d0d, 0.75).setInteractive().setDepth(600);
      title(this, 960, 330, 'THEY TOOK YOUR RAM', 120, '#ff6b5e').setDepth(601);
      body(this, 960, 450, this.level.endless ? `You held out for ${this.sim.wave} waves. Best: ${save.bestWave}.` : 'It now autocompletes emails in a desert somewhere.', 38, 1200).setDepth(601);
      button(this, 960, 620, 420, 110, 'TRY AGAIN', () => this.scene.restart({ level: this.level }), 0x2fa84f, 50).setDepth(601);
      button(this, 960, 750, 260, 76, 'MENU', () => this.scene.start('menu', { levels: true }), 0x3d4b5f, 34).setDepth(601);
    });
  }
}
