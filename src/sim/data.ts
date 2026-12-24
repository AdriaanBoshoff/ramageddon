// All balance numbers live here. Distances are in board columns, times in seconds.
// Reference scale: one basic shot = 20 damage, one basic enemy = 200 health.

export const LANES = 5;
export const COLS = 9;
export const SPAWN_X = COLS + 0.7;

export type DefenderId = 'psu' | 'mouse' | 'heatsink' | 'bsod' | 'aio' | 'energy' | 'gpu' | 'keyboard';
export type EnemyId = 'investor' | 'hardhat' | 'vault' | 'crypto' | 'parachute' | 'bulldozer' | 'zuck' | 'jensen' | 'tusk' | 'boss';
export type ShotKind = 'click' | 'coolant' | 'keycap';

/** What a level changes. `text` is shown to the player. Everything not listed stays as it was. */
export interface Upgrade {
  cost: number;
  text: string;
  hp?: number;
  /** Damage of a shot, beam, mine or bomb. */
  damage?: number;
  /** Volts made each time. */
  amount?: number;
  /** Bulldozers have to grind through it instead of flattening it at once. */
  tough?: boolean;
  /** A shot also hits enemies this close to its target. */
  splash?: number;
  /** A mine boots again after it goes off. */
  reboots?: boolean;
  /** Cells around a bomb that it reaches. */
  radius?: number;
}

export interface DefenderDef {
  id: DefenderId;
  name: string;
  cost: number;
  hp: number;
  /** Seconds before this card can be used again. */
  recharge: number;
  /** Card is still recharging when a level starts. */
  startsCold?: boolean;
  blurb: string;
  shoot?: { kind: ShotKind; damage: number; every: number; lanes: number[]; slow?: number };
  beam?: { damage: number; every: number };
  produce?: { amount: number; every: number; first: number };
  mine?: { damage: number; arm: number };
  bomb?: { damage: number; fuse: number };
  /** Level 2 and level 3. */
  upgrades: Upgrade[];
}

export const DEFENDERS: Record<DefenderId, DefenderDef> = {
  psu: {
    id: 'psu', name: 'Power Buddy', cost: 50, hp: 300, recharge: 7.5,
    blurb: 'Makes volts. 80+ Gold rated, 100% emotionally supportive.',
    produce: { amount: 25, every: 20, first: 6 },
    upgrades: [{ cost: 75, text: 'makes 50 volts at a time', amount: 50 }, { cost: 150, text: 'makes 75 volts at a time', amount: 75 }],
  },
  mouse: {
    id: 'mouse', name: 'Mouse-keteer', cost: 100, hp: 300, recharge: 7.5,
    blurb: 'Fires clicks down its lane. Swears it has 26,000 DPI.',
    shoot: { kind: 'click', damage: 20, every: 1.4, lanes: [0] },
    upgrades: [{ cost: 125, text: 'double damage', damage: 40 }, { cost: 250, text: 'four times the damage', damage: 80 }],
  },
  heatsink: {
    id: 'heatsink', name: 'Chonk Sink', cost: 50, hp: 3600, recharge: 15, startsCold: true,
    blurb: 'A wall of aluminium. Blocks suits, and bulldozers once upgraded.',
    upgrades: [{ cost: 75, text: 'thicker, and holds back bulldozers', hp: 5400, tough: true }, { cost: 150, text: 'holds back bulldozers for 10 seconds', hp: 9000 }],
  },
  bsod: {
    id: 'bsod', name: 'Blue Screen', cost: 25, hp: 300, recharge: 12, startsCold: true,
    blurb: 'Takes 12 s to boot, then crashes whoever steps on it. Destroys bulldozers.',
    mine: { damage: 1800, arm: 12 },
    upgrades: [{ cost: 50, text: 'crashes harder', damage: 2700 }, { cost: 250, text: 'reboots itself after every crash', reboots: true }],
  },
  aio: {
    id: 'aio', name: 'Liquid Cooler', cost: 175, hp: 300, recharge: 5,
    blurb: 'Coolant blobs slow millionaires to a quarterly pace.',
    shoot: { kind: 'coolant', damage: 20, every: 1.4, lanes: [0], slow: 5 },
    upgrades: [{ cost: 175, text: 'double damage', damage: 40 }, { cost: 300, text: 'splashes everyone near the target', damage: 60, splash: 0.9 }],
  },
  energy: {
    id: 'energy', name: 'Energy Drink', cost: 150, hp: 9999, recharge: 38, startsCold: true,
    blurb: 'Explodes in a 3x3 area. Contains 900% daily caffeine.',
    bomb: { damage: 1800, fuse: 1.1 },
    upgrades: [{ cost: 250, text: 'double damage for every can from now on', damage: 3600 }, { cost: 500, text: 'a 5x5 explosion from now on', radius: 2 }],
  },
  gpu: {
    id: 'gpu', name: 'Ray Tracer', cost: 275, hp: 300, recharge: 7.5,
    blurb: 'A beam that hits everyone in the lane. Costs a kidney.',
    beam: { damage: 60, every: 3 },
    upgrades: [{ cost: 300, text: 'double damage', damage: 120 }, { cost: 550, text: 'four times the damage', damage: 240 }],
  },
  keyboard: {
    id: 'keyboard', name: 'Clacky', cost: 325, hp: 300, recharge: 7.5,
    blurb: 'Launches keycaps into three lanes. Your flatmates hate it.',
    shoot: { kind: 'keycap', damage: 20, every: 1.4, lanes: [-1, 0, 1] },
    upgrades: [{ cost: 325, text: 'double damage', damage: 40 }, { cost: 650, text: 'four times the damage', damage: 80 }],
  },
};
export const MAX_LEVEL = 3;
/** Everything the upgrades up to this level add up to. */
export const perks = (id: DefenderId, level: number): Partial<Upgrade> => Object.assign({}, ...DEFENDERS[id].upgrades.slice(0, level - 1));
export const DEFENDER_ORDER: DefenderId[] = ['psu', 'mouse', 'heatsink', 'bsod', 'aio', 'energy', 'gpu', 'keyboard'];

export interface EnemyDef {
  id: EnemyId;
  name: string;
  hp: number;
  /** Extra health in front of hp. When it is gone the armour visibly falls off. */
  armor: number;
  speed: number;
  /** Damage per second to whatever blocks the way. */
  dps: number;
  /** Cost in the wave budget. */
  weight: number;
  /** Earliest wave in which it can show up. */
  minWave: number;
  crush?: boolean;
  /** Mines hit it this many times harder. */
  mineWeakness?: number;
  boss?: boolean;
  /** How many lanes above and below its own a big boss also fills. */
  laneReach?: number;
}

export const ENEMIES: Record<EnemyId, EnemyDef> = {
  investor: { id: 'investor', name: 'Angel Investor', hp: 200, armor: 0, speed: 0.21, dps: 100, weight: 1, minWave: 0 },
  hardhat: { id: 'hardhat', name: 'Groundbreaker', hp: 200, armor: 370, speed: 0.21, dps: 100, weight: 2, minWave: 2 },
  crypto: { id: 'crypto', name: 'Crypto Bro', hp: 280, armor: 0, speed: 0.38, dps: 120, weight: 2, minWave: 3 },
  vault: { id: 'vault', name: 'Vault Banker', hp: 200, armor: 1100, speed: 0.2, dps: 100, weight: 4, minWave: 4 },
  parachute: { id: 'parachute', name: 'Golden Parachute', hp: 240, armor: 0, speed: 0.21, dps: 100, weight: 3, minWave: 3 },
  bulldozer: { id: 'bulldozer', name: 'Zoning Mogul', hp: 2400, armor: 0, speed: 0.14, dps: 0, weight: 8, minWave: 5, crush: true, mineWeakness: 2 },
  zuck: { id: 'zuck', name: 'Mark Zuckerborg', hp: 1300, armor: 0, speed: 0.1, dps: 200, weight: 0, minWave: 0, boss: true },
  tusk: { id: 'tusk', name: 'Elon Tusk', hp: 2400, armor: 0, speed: 0.09, dps: 300, weight: 0, minWave: 0, boss: true },
  jensen: { id: 'jensen', name: 'Jensen Wrong', hp: 2800, armor: 0, speed: 0.09, dps: 350, weight: 0, minWave: 0, boss: true },
  boss: { id: 'boss', name: 'Ram Altman', hp: 8000, armor: 0, speed: 0.055, dps: 0, weight: 0, minWave: 0, crush: true, boss: true, laneReach: 1 },
};

/** Endless mode: from this wave on, enemies gain health every wave. Without it, a fully upgraded lawn never loses. */
export const TOUGHER_AFTER = 30;
export const TOUGHER_BY = 0.03;

export interface LevelDef {
  id: number;
  name: string;
  intro: string;
  cards: DefenderId[];
  /** Card you win by beating this level. */
  unlock?: DefenderId;
  enemies: EnemyId[];
  waves: number;
  /** Budget of wave w (0-based) is base + growth * w, times 2.2 on a big wave. */
  base: number;
  growth: number;
  /** 0-based wave indexes announced as a hostile takeover. */
  bigWaves: number[];
  startVolts: number;
  /** Arrives with the last wave. */
  boss?: EnemyId;
  endless?: boolean;
}

export const LEVELS: LevelDef[] = [
  { id: 1, name: 'First Boot', intro: 'Grab volts, plug in hardware, keep the suits away from your RAM.', cards: ['psu', 'mouse'], unlock: 'heatsink', enemies: ['investor'], waves: 6, base: 1, growth: 0.35, bigWaves: [5], startVolts: 150 },
  { id: 2, name: 'Breaking Ground', intro: 'They brought hard hats. Gold ones.', cards: ['psu', 'mouse', 'heatsink'], unlock: 'bsod', enemies: ['investor', 'hardhat'], waves: 8, base: 1, growth: 0.4, bigWaves: [7], startVolts: 100 },
  { id: 3, name: 'To The Moon', intro: 'Crypto bros are fast. Their portfolios, less so.', cards: ['psu', 'mouse', 'heatsink', 'bsod'], unlock: 'aio', enemies: ['investor', 'hardhat', 'crypto'], waves: 10, base: 1, growth: 0.38, bigWaves: [4, 9], startVolts: 100 },
  { id: 4, name: 'Too Big To Fail', intro: 'That is a literal vault door. Also, Mark Zuckerborg would like your data.', cards: ['psu', 'mouse', 'heatsink', 'bsod', 'aio'], unlock: 'energy', enemies: ['investor', 'hardhat', 'crypto', 'vault'], waves: 12, base: 1, growth: 0.45, bigWaves: [5, 11], startVolts: 100, boss: 'zuck' },
  { id: 5, name: 'The More You Buy', intro: 'CEOs drop in by golden parachute. Then Jensen Wrong raises the MSRP.', cards: ['psu', 'mouse', 'heatsink', 'bsod', 'aio', 'energy'], unlock: 'gpu', enemies: ['investor', 'hardhat', 'crypto', 'vault', 'parachute'], waves: 14, base: 1, growth: 0.46, bigWaves: [6, 13], startVolts: 100, boss: 'jensen' },
  { id: 6, name: 'Rezoned', intro: 'Bulldozers flatten everything, but a Blue Screen crashes them. Elon Tusk brought rockets.', cards: ['psu', 'mouse', 'heatsink', 'bsod', 'aio', 'energy', 'gpu'], unlock: 'keyboard', enemies: ['investor', 'hardhat', 'crypto', 'vault', 'parachute', 'bulldozer'], waves: 16, base: 1, growth: 0.54, bigWaves: [7, 15], startVolts: 100, boss: 'tusk' },
  { id: 7, name: 'Ram Altman', intro: 'He needs your RAM for a slightly bigger model. His data center has legs.', cards: DEFENDER_ORDER, enemies: ['investor', 'hardhat', 'crypto', 'vault', 'parachute', 'bulldozer'], waves: 14, base: 1, growth: 0.65, bigWaves: [6, 13], startVolts: 100, boss: 'boss' },
  { id: 8, name: 'Infinite Growth', intro: 'Endless mode. The line must go up.', cards: DEFENDER_ORDER, enemies: ['investor', 'hardhat', 'crypto', 'vault', 'parachute', 'bulldozer'], waves: Infinity, base: 1, growth: 0.6, bigWaves: [], startVolts: 100, endless: true },
];
