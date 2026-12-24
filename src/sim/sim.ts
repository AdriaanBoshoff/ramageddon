// The rules of the game with no graphics. The Phaser scene calls step() and reacts to events,
// and the balance bot calls the same step() to play whole levels in milliseconds.
import { COLS, DEFENDERS, ENEMIES, LANES, SPAWN_X, TOUGHER_AFTER, TOUGHER_BY, perks } from './data.ts';
import type { DefenderId, EnemyId, LevelDef, ShotKind } from './data.ts';

export interface Defender {
  uid: number; id: DefenderId; lane: number; col: number; hp: number; maxHp: number;
  timer: number; armed: boolean; level: number;
}
export interface Enemy {
  uid: number; id: EnemyId; lane: number; x: number; hp: number; armor: number; maxHp: number; maxArmor: number; speed: number;
  slow: number; eating: boolean; wave: number;
  /** Seconds until a parachutist lands. It cannot be hit or act before that. */
  air: number;
  summon: number;
  /** Seconds left as a hologram. Nothing can hit it meanwhile. */
  ghost: number;
}
/** A rocket on its way to a cell. */
export interface Strike { lane: number; col: number; left: number }
export interface Shot { uid: number; kind: ShotKind; lane: number; x: number; damage: number; slow: number; splash: number }
export interface Volt { uid: number; amount: number; lane: number; x: number; life: number; sky: boolean }
export interface Vacuum { lane: number; x: number; state: 'ready' | 'running' | 'gone' }

export type SimEvent =
  | { t: 'fire'; d: Defender; shots: Shot[] }
  | { t: 'beam'; d: Defender }
  | { t: 'hit'; e: Enemy; armor: boolean; kind: ShotKind | 'beam' | 'blast'; x: number }
  | { t: 'armorOff'; e: Enemy }
  | { t: 'enemyDead'; e: Enemy; blast: boolean }
  | { t: 'spawn'; e: Enemy }
  | { t: 'land'; e: Enemy }
  | { t: 'bite'; d: Defender }
  | { t: 'crush'; d: Defender }
  | { t: 'defenderDead'; d: Defender }
  | { t: 'placed'; d: Defender }
  | { t: 'removed'; d: Defender }
  | { t: 'upgraded'; id: DefenderId; d?: Defender }
  | { t: 'armed'; d: Defender }
  | { t: 'blast'; lane: number; col: number; id: DefenderId; level: number }
  | { t: 'volt'; v: Volt; from?: Defender }
  | { t: 'voltGone'; v: Volt; collected: boolean }
  | { t: 'waveWarning'; final: boolean }
  | { t: 'wave'; number: number }
  | { t: 'boss'; id: EnemyId }
  | { t: 'priceHike'; e: Enemy }
  | { t: 'hologram'; e: Enemy }
  | { t: 'launch'; e: Enemy; s: Strike }
  | { t: 'strike'; s: Strike; d?: Defender }
  | { t: 'drain'; e: Enemy; amount: number }
  | { t: 'vacuum'; v: Vacuum }
  | { t: 'win' }
  | { t: 'lose'; e: Enemy };

/** Jensen Wrong's special: everything costs more for a while. */
export const HIKE_FACTOR = 1.5;
const HIKE_TIME = 8;
const DRAIN = 50;
const GHOST_TIME = 4;
export const ROCKET_TIME = 3;
const ROCKET_DAMAGE = 1200;
/** Damage per second of a bulldozer that is stuck on a tough wall. */
const GRIND = 900;
export const SHOT_SPEED = 5.2;
const MAX_WAVE_WAIT = 26;
/** Shortest gap between waves. It starts long, so there is time to build, and shrinks with every wave. */
const minWait = (wave: number): number => Math.max(7, 26 - 1.8 * wave);
const BIG_WAVE_WARNING = 4;

export class Sim {
  readonly level: LevelDef;
  time = 0;
  volts: number;
  defenders: Defender[] = [];
  enemies: Enemy[] = [];
  shots: Shot[] = [];
  drops: Volt[] = [];
  vacuums: Vacuum[] = [];
  strikes: Strike[] = [];
  /** Seconds left on each card. */
  cooldown = {} as Record<DefenderId, number>;
  /** An energy drink explodes at once, so its card is upgraded instead of the can on the lawn. */
  energyLevel = 1;
  /** Number of waves already released. */
  wave = 0;
  over: 'win' | 'lose' | null = null;
  kills = 0;
  /** Seconds left of the current price hike. */
  hike = 0;

  private events: SimEvent[] = [];
  private uid = 1;
  private seed: number;
  private nextSky = 5;
  private nextWave: number;
  private sinceWave = 0;
  private waveHealth = 0;
  private queue: { at: number; id: EnemyId; lane: number; wave: number }[] = [];
  private laneAge = new Array<number>(LANES).fill(0);
  private warned = false;

  constructor(level: LevelDef, seed = (Math.random() * 2 ** 31) | 0) {
    this.level = level;
    this.seed = seed;
    this.volts = level.startVolts;
    this.nextWave = level.id === 1 ? 20 : 30;
    for (const id of level.cards) this.cooldown[id] = DEFENDERS[id].startsCold ? DEFENDERS[id].recharge * 0.6 : 0;
    for (let lane = 0; lane < LANES; lane++) this.vacuums.push({ lane, x: -0.45, state: 'ready' });
  }

  /** Seeded random numbers (mulberry32), so a level can be replayed exactly in tests. */
  private rnd(): number {
    this.seed = (this.seed + 0x6d2b79f5) | 0;
    let t = Math.imul(this.seed ^ (this.seed >>> 15), 1 | this.seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }

  // ---------- Player actions ----------

  at(lane: number, col: number): Defender | undefined {
    return this.defenders.find((d) => d.lane === lane && d.col === col);
  }

  cost(id: DefenderId): number {
    return this.price(DEFENDERS[id].cost);
  }

  private price(volts: number): number {
    return Math.round((volts * (this.hike > 0 ? HIKE_FACTOR : 1)) / 5) * 5;
  }

  /** Price of the next level, or null at the highest one. */
  upgradeCost(id: DefenderId, level: number): number | null {
    const next = DEFENDERS[id].upgrades[level - 1];
    return next ? this.price(next.cost) : null;
  }

  /** Raises a defender by one level and repairs it. */
  upgrade(lane: number, col: number): boolean {
    const d = this.at(lane, col);
    if (!d || DEFENDERS[d.id].bomb || !this.pay(this.upgradeCost(d.id, d.level))) return false;
    d.level++;
    d.maxHp = perks(d.id, d.level).hp ?? d.maxHp;
    d.hp = d.maxHp;
    this.emit({ t: 'upgraded', id: d.id, d });
    return true;
  }

  upgradeEnergy(): boolean {
    if (!this.level.cards.includes('energy') || !this.pay(this.upgradeCost('energy', this.energyLevel))) return false;
    this.energyLevel++;
    this.emit({ t: 'upgraded', id: 'energy' });
    return true;
  }

  private pay(cost: number | null): boolean {
    if (this.over || cost === null || this.volts < cost) return false;
    this.volts -= cost;
    return true;
  }

  canAfford(id: DefenderId): boolean {
    return this.volts >= this.cost(id) && this.cooldown[id] <= 0;
  }

  place(id: DefenderId, lane: number, col: number): boolean {
    if (this.over || !this.level.cards.includes(id) || !this.canAfford(id)) return false;
    if (lane < 0 || lane >= LANES || col < 0 || col >= COLS || this.at(lane, col)) return false;
    const def = DEFENDERS[id];
    const d: Defender = { uid: this.uid++, id, lane, col, hp: def.hp, maxHp: def.hp, timer: 0, armed: false, level: def.bomb ? this.energyLevel : 1 };
    if (def.produce) d.timer = def.produce.first;
    else if (def.mine) d.timer = def.mine.arm;
    else if (def.bomb) d.timer = def.bomb.fuse;
    else if (def.beam) d.timer = 1;
    else if (def.shoot) d.timer = 0.4;
    this.volts -= this.cost(id);
    this.cooldown[id] = def.recharge;
    this.defenders.push(d);
    this.emit({ t: 'placed', d });
    return true;
  }

  remove(lane: number, col: number): boolean {
    const d = this.at(lane, col);
    if (!d || this.over) return false;
    this.defenders = this.defenders.filter((o) => o !== d);
    this.emit({ t: 'removed', d });
    return true;
  }

  collect(uid: number): boolean {
    const v = this.drops.find((o) => o.uid === uid);
    if (!v || this.over) return false;
    this.volts += v.amount;
    this.drops = this.drops.filter((o) => o !== v);
    this.emit({ t: 'voltGone', v, collected: true });
    return true;
  }

  /** 0..1 for the progress bar. */
  get progress(): number {
    return this.level.endless ? 0 : this.wave / this.level.waves;
  }

  // ---------- Simulation ----------

  step(dt: number): SimEvent[] {
    if (!this.over) {
      this.time += dt;
      this.hike = Math.max(0, this.hike - dt);
      for (const id of this.level.cards) this.cooldown[id] = Math.max(0, this.cooldown[id] - dt);
      this.stepWaves(dt);
      this.stepVolts(dt);
      this.stepDefenders(dt);
      this.stepShots(dt);
      this.stepEnemies(dt);
      this.stepVacuums(dt);
      this.stepStrikes(dt);
      this.checkEnd();
    }
    const out = this.events;
    this.events = [];
    return out;
  }

  private emit(e: SimEvent): void { this.events.push(e); }

  private isBig(w: number): boolean {
    return this.level.endless ? w % 5 === 4 : this.level.bigWaves.includes(w);
  }

  private stepWaves(dt: number): void {
    for (const q of this.queue) if (q.at <= this.time) this.spawn(q.id, q.lane, q.wave);
    this.queue = this.queue.filter((q) => q.at > this.time);

    if (this.wave >= this.level.waves) return;
    this.sinceWave += dt;
    this.nextWave -= dt;
    // Reward fast play: once half of the last wave's health is gone, bring the next one forward.
    if (this.wave > 0 && this.sinceWave > minWait(this.wave) - BIG_WAVE_WARNING && !this.queue.length && this.nextWave > BIG_WAVE_WARNING) {
      const left = this.enemies.reduce((s, e) => s + (e.wave === this.wave - 1 ? e.hp + e.armor : 0), 0);
      if (left <= this.waveHealth * 0.5) this.nextWave = BIG_WAVE_WARNING;
    }
    const big = this.isBig(this.wave);
    if (big && !this.warned && this.nextWave <= BIG_WAVE_WARNING) {
      this.warned = true;
      this.emit({ t: 'waveWarning', final: this.wave === this.level.waves - 1 });
    }
    if (this.nextWave <= 0) this.releaseWave(big);
  }

  private releaseWave(big: boolean): void {
    const w = this.wave;
    const { base, growth, enemies } = this.level;
    let budget = Math.max(1, Math.round((base + growth * w) * (big ? 2.2 : 1)));
    const picks: EnemyId[] = [];
    if (this.level.boss && w === this.level.waves - 1) {
      picks.push(this.level.boss);
      this.emit({ t: 'boss', id: this.level.boss });
    }
    // Introduce each new type exactly once, early, so the player gets to meet it.
    const newest = enemies[enemies.length - 1];
    if (this.level.unlock && w === ENEMIES[newest].minWave && w > 0) {
      picks.push(newest);
      budget -= ENEMIES[newest].weight;
    }
    while (budget > 0 && picks.length < 40) {
      const pool = enemies.filter((id) => ENEMIES[id].weight <= budget && ENEMIES[id].minWave <= w);
      const id = pool[Math.floor(this.rnd() * pool.length)];
      picks.push(id);
      budget -= ENEMIES[id].weight;
    }
    this.waveHealth = picks.reduce((s, id) => s + ENEMIES[id].hp + ENEMIES[id].armor, 0) * this.toughness(w);
    picks.forEach((id, i) => {
      const lane = ENEMIES[id].boss ? 2 : this.pickLane();
      this.queue.push({ at: this.time + i * (big ? 0.7 : 1.3) + this.rnd() * 0.8, id, lane, wave: w });
    });
    this.wave++;
    this.emit({ t: 'wave', number: this.wave });
    this.warned = false;
    this.sinceWave = 0;
    this.nextWave = MAX_WAVE_WAIT;
  }

  /** Prefer lanes that have been quiet, so no lane is flooded or forgotten. */
  private pickLane(): number {
    this.laneAge = this.laneAge.map((a) => a + 1);
    const total = this.laneAge.reduce((s, a) => s + a * a, 0);
    let r = this.rnd() * total;
    let lane = 0;
    for (; lane < LANES - 1; lane++) { r -= this.laneAge[lane] ** 2; if (r <= 0) break; }
    this.laneAge[lane] = 0;
    return lane;
  }

  /** Health factor for enemies of a wave. */
  private toughness(wave: number): number {
    return this.level.endless ? 1 + TOUGHER_BY * Math.max(0, wave - TOUGHER_AFTER + 1) : 1;
  }

  private spawn(id: EnemyId, lane: number, wave: number, x = SPAWN_X): Enemy {
    const def = ENEMIES[id];
    const hp = def.hp * this.toughness(wave), armor = def.armor * this.toughness(wave);
    const e: Enemy = {
      uid: this.uid++, id, lane, x: id === 'parachute' ? 3.5 + Math.floor(this.rnd() * 4) : x,
      hp, armor, maxHp: hp, maxArmor: armor, speed: def.speed * (0.92 + this.rnd() * 0.16),
      slow: 0, eating: false, wave, air: id === 'parachute' ? 3.5 : 0, summon: 9, ghost: 0,
    };
    this.enemies.push(e);
    this.emit({ t: 'spawn', e });
    return e;
  }

  private stepVolts(dt: number): void {
    this.nextSky -= dt;
    if (this.nextSky <= 0) {
      this.nextSky = 8.5 + this.rnd() * 2.5;
      this.dropVolt({ amount: 25, lane: 0.5 + this.rnd() * (LANES - 1), x: 0.6 + this.rnd() * (COLS - 1.2), sky: true });
    }
    for (const v of this.drops) {
      v.life -= dt;
      if (v.life <= 0) this.emit({ t: 'voltGone', v, collected: false });
    }
    this.drops = this.drops.filter((v) => v.life > 0);
  }

  private dropVolt(v: Omit<Volt, 'uid' | 'life'>, from?: Defender): void {
    const volt: Volt = { ...v, uid: this.uid++, life: v.sky ? 15 : 11 };
    this.drops.push(volt);
    this.emit({ t: 'volt', v: volt, from });
  }

  private inLane(e: Enemy, lane: number): boolean {
    return Math.abs(e.lane - lane) <= (ENEMIES[e.id].laneReach ?? 0);
  }

  private hittable(e: Enemy): boolean { return e.air <= 0 && e.ghost <= 0 && e.hp > 0; }

  private stepDefenders(dt: number): void {
    for (const d of [...this.defenders]) {
      if (d.hp <= 0) continue;
      const def = DEFENDERS[d.id];
      const perk = perks(d.id, d.level);
      d.timer -= dt;
      const cx = d.col + 0.5;
      const target = (lane: number) =>
        this.enemies.some((e) => this.hittable(e) && this.inLane(e, lane) && e.x > cx - 0.3 && e.x < COLS + 0.35);

      if (def.produce && d.timer <= 0) {
        d.timer = def.produce.every;
        this.dropVolt({ amount: perk.amount ?? def.produce.amount, lane: d.lane + 0.7, x: cx + (this.rnd() - 0.5) * 0.4, sky: false }, d);
      } else if (def.shoot && d.timer <= 0) {
        const lanes = def.shoot.lanes.map((o) => d.lane + o).filter((l) => l >= 0 && l < LANES);
        if (lanes.some(target)) {
          d.timer = def.shoot.every;
          const shots = lanes.map((lane): Shot => ({
            uid: this.uid++, kind: def.shoot!.kind, lane, x: cx + 0.3, damage: perk.damage ?? def.shoot!.damage, slow: def.shoot!.slow ?? 0, splash: perk.splash ?? 0,
          }));
          this.shots.push(...shots);
          this.emit({ t: 'fire', d, shots });
        }
      } else if (def.beam && d.timer <= 0) {
        if (target(d.lane)) {
          d.timer = def.beam.every;
          this.emit({ t: 'beam', d });
          for (const e of [...this.enemies]) {
            if (this.hittable(e) && this.inLane(e, d.lane) && e.x > cx - 0.3) this.damage(e, perk.damage ?? def.beam.damage, 'beam');
          }
        }
      } else if (def.mine) {
        if (!d.armed && d.timer <= 0) { d.armed = true; this.emit({ t: 'armed', d }); }
        if (d.armed && this.enemies.some((e) => this.hittable(e) && this.inLane(e, d.lane) && Math.abs(e.x - cx) < 0.55)) {
          if (perk.reboots) { d.armed = false; d.timer = def.mine.arm; } else this.killDefender(d, false);
          this.blast(d, 0, 0.8, perk.damage ?? def.mine.damage);
        }
      } else if (def.bomb && d.timer <= 0) {
        this.killDefender(d, false);
        const reach = perk.radius ?? 1;
        this.blast(d, reach, reach + 0.6, perk.damage ?? def.bomb.damage);
      }
    }
  }

  private blast(d: Defender, laneReach: number, xReach: number, damage: number): void {
    this.emit({ t: 'blast', lane: d.lane, col: d.col, id: d.id, level: d.level });
    for (const e of [...this.enemies]) {
      const near = Math.abs(e.lane - d.lane) <= laneReach + (ENEMIES[e.id].laneReach ?? 0);
      if (this.hittable(e) && near && Math.abs(e.x - d.col - 0.5) <= xReach) {
        const factor = ENEMIES[e.id].boss ? 0.5 : d.id === 'bsod' ? ENEMIES[e.id].mineWeakness ?? 1 : 1;
        this.damage(e, damage * factor, 'blast');
      }
    }
  }

  private damage(e: Enemy, amount: number, kind: ShotKind | 'beam' | 'blast', slow = 0): void {
    if (e.hp <= 0) return;
    const hadArmor = e.armor > 0;
    if (hadArmor) {
      const absorbed = Math.min(e.armor, amount);
      e.armor -= absorbed;
      amount -= absorbed;
    }
    e.hp -= amount;
    if (slow && !ENEMIES[e.id].boss) e.slow = slow;
    this.emit({ t: 'hit', e, armor: hadArmor, kind, x: e.x });
    if (e.hp <= 0) {
      this.kills++;
      this.enemies = this.enemies.filter((o) => o !== e);
      this.emit({ t: 'enemyDead', e, blast: kind === 'blast' });
    } else if (hadArmor && e.armor <= 0) this.emit({ t: 'armorOff', e });
  }

  private stepShots(dt: number): void {
    for (const s of this.shots) {
      const from = s.x;
      s.x += SHOT_SPEED * dt;
      let best: Enemy | undefined;
      for (const e of this.enemies) {
        const front = e.x - (e.id === 'boss' ? 0.8 : 0.2);
        if (this.hittable(e) && this.inLane(e, s.lane) && front <= s.x && e.x + 0.5 >= from && (!best || e.x < best.x)) best = e;
      }
      if (best) {
        const { x } = best;
        const hit = s.splash ? this.enemies.filter((e) => this.hittable(e) && this.inLane(e, s.lane) && Math.abs(e.x - x) <= s.splash) : [best];
        for (const e of hit) this.damage(e, s.damage, s.kind, s.slow);
        s.x = Infinity;
      }
    }
    this.shots = this.shots.filter((s) => s.x < COLS + 1);
  }

  private stepEnemies(dt: number): void {
    for (const e of [...this.enemies]) {
      if (e.air > 0) {
        e.air -= dt;
        if (e.air <= 0) this.emit({ t: 'land', e });
        continue;
      }
      const def = ENEMIES[e.id];
      e.slow = Math.max(0, e.slow - dt);
      e.ghost = Math.max(0, e.ghost - dt);
      const rate = e.slow > 0 ? 0.5 : 1;
      const reach = def.laneReach ? 1.0 : 0.35;
      const blockers = this.defenders.filter((d) => {
        const gap = e.x - (d.col + 0.5);
        return this.inLane(e, d.lane) && gap > -0.35 && gap < reach + 0.15 && !DEFENDERS[d.id].bomb && !(DEFENDERS[d.id].mine && d.armed);
      });
      e.eating = false;
      if (blockers.length && def.crush) {
        for (const d of blockers) {
          if (perks(d.id, d.level).tough) {
            e.eating = true;
            this.wear(d, GRIND * rate * dt, 200);
            if (d.hp > 0) continue;
          }
          this.emit({ t: 'crush', d });
          this.killDefender(d, true);
        }
      } else if (blockers.length) {
        const d = blockers.reduce((a, b) => (b.col > a.col ? b : a));
        e.eating = true;
        this.wear(d, def.dps * rate * dt, 50);
        if (d.hp <= 0) this.killDefender(d, true);
      }
      if (!e.eating) e.x -= e.speed * rate * dt;
      if (def.boss) {
        e.summon -= dt;
        if (e.summon <= 0) {
          e.summon = 13;
          if (e.id === 'jensen') {
            this.hike = HIKE_TIME;
            this.emit({ t: 'priceHike', e });
          } else if (e.id === 'zuck') {
            e.ghost = GHOST_TIME;
            this.emit({ t: 'hologram', e });
          } else if (e.id === 'tusk') {
            const d = this.defenders[Math.floor(this.rnd() * this.defenders.length)];
            if (d) {
              const s: Strike = { lane: d.lane, col: d.col, left: ROCKET_TIME };
              this.strikes.push(s);
              this.emit({ t: 'launch', e, s });
            }
          } else {
            const amount = Math.min(DRAIN, this.volts);
            this.volts -= amount;
            this.emit({ t: 'drain', e, amount });
          }
          this.spawn(this.rnd() < 0.5 ? 'investor' : 'hardhat', Math.floor(this.rnd() * LANES), e.wave, Math.min(SPAWN_X, e.x + 0.4));
        }
      }
      if (e.x < -0.15) {
        for (const v of this.vacuums) {
          if (v.state === 'ready' && this.inLane(e, v.lane)) { v.state = 'running'; this.emit({ t: 'vacuum', v }); }
        }
      }
      if (e.x < -0.9 && !this.over) {
        this.over = 'lose';
        this.emit({ t: 'lose', e });
      }
    }
  }

  /** Steady damage. Reports a bite each time another `chunk` of health is gone. */
  private wear(d: Defender, amount: number, chunk: number): void {
    const before = Math.floor(d.hp / chunk);
    d.hp -= amount;
    if (Math.floor(d.hp / chunk) !== before) this.emit({ t: 'bite', d });
  }

  private killDefender(d: Defender, loud: boolean): void {
    d.hp = 0;
    this.defenders = this.defenders.filter((o) => o !== d);
    this.emit(loud ? { t: 'defenderDead', d } : { t: 'removed', d });
  }

  private stepVacuums(dt: number): void {
    for (const v of this.vacuums) {
      if (v.state !== 'running') continue;
      const from = v.x;
      v.x += 4.2 * dt;
      for (const e of [...this.enemies]) {
        if (!this.hittable(e) || !this.inLane(e, v.lane) || e.x > v.x + 0.3) continue;
        if (!ENEMIES[e.id].boss) this.damage(e, 99999, 'blast');
        else if (e.x > from + 0.3 || from < -0.4) this.damage(e, 1500, 'blast');
      }
      if (v.x > COLS + 1) v.state = 'gone';
    }
  }

  private stepStrikes(dt: number): void {
    for (const s of this.strikes) {
      s.left -= dt;
      if (s.left > 0) continue;
      const d = this.at(s.lane, s.col);
      this.emit({ t: 'strike', s, d });
      if (!d) continue;
      d.hp -= ROCKET_DAMAGE;
      if (d.hp <= 0) this.killDefender(d, true);
    }
    this.strikes = this.strikes.filter((s) => s.left > 0);
  }

  private checkEnd(): void {
    if (this.over || this.wave < this.level.waves || this.queue.length || this.enemies.length) return;
    this.over = 'win';
    this.emit({ t: 'win' });
  }
}
