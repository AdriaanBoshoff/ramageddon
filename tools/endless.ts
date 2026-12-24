// Usage: npm run endless [games]. A stronger player than the balance bot, to see how far endless mode can go,
// with and without upgrades. It starts with 4000 volts, so a bad opening does not hide the late game. Prints the wave where each game ended (middle, worst, best).
import { ENEMIES, LANES, LEVELS } from '../src/sim/data.ts';
import type { DefenderId } from '../src/sim/data.ts';
import { Sim } from '../src/sim/sim.ts';

const LANE_PLAN: DefenderId[] = ['psu', 'psu', 'gpu', 'gpu', 'keyboard', 'aio', 'gpu', 'heatsink', 'bsod'];

function think(sim: Sim, upgrades: boolean): void {
  for (const v of [...sim.drops]) if (v.life < 10) sim.collect(v.uid);
  const foes = sim.enemies.filter((e) => e.air <= 0);
  const threat = (lane: number) => foes.filter((e) => Math.abs(e.lane - lane) < 1).reduce((s, e) => s + (e.hp + e.armor) / Math.max(1, e.x), 0);
  if (sim.canAfford('energy')) {
    const worth = (x: number, lane: number) => foes.filter((o) => Math.abs(o.lane - lane) <= 1 && Math.abs(o.x - x) < 1.4).reduce((s, o) => s + o.hp + o.armor, 0);
    const best = foes.filter((e) => e.x < 8.5).sort((a, b) => worth(b.x, b.lane) - worth(a.x, a.lane))[0];
    if (best && worth(best.x, best.lane) > 2500) for (const col of [Math.floor(best.x), Math.floor(best.x) - 1]) if (sim.place('energy', best.lane, col)) return;
  }
  const lanes = [2, 1, 3, 0, 4].sort((a, b) => threat(b) - threat(a));
  for (const col of [0, 1]) for (const lane of lanes) if (!sim.at(lane, col) && sim.place('psu', lane, col)) return;
  if (sim.canAfford('bsod')) for (const e of foes) if (ENEMIES[e.id].crush && !ENEMIES[e.id].boss && e.x > 3) {
    if (sim.place('bsod', e.lane, Math.max(2, Math.floor(e.x - 2.4)))) return;
  }
  const guns = sim.defenders.filter((d) => d.col >= 2 && d.col <= 6 && d.id !== 'heatsink' && d.id !== 'bsod').length;
  // Generators first: they pay for everything after them.
  if (upgrades && guns >= 8) for (const d of sim.defenders) if (d.id === 'psu' && sim.upgrade(d.lane, d.col)) return;
  for (const col of [2, 3, 4, 5, 6, 7, 8]) for (const lane of lanes) {
    const d = sim.at(lane, col), want = LANE_PLAN[col];
    // Swap a cheap gun for the planned one, but only when nobody is close.
    if (d && d.id !== want && sim.canAfford(want) && !foes.some((e) => e.lane === lane && e.x < col + 2)) sim.remove(lane, col);
    if (!sim.at(lane, col) && sim.place(want, lane, col)) return;
  }
  // Finish the guns before polishing them.
  if (!upgrades || guns < 18) return;
  const order = [...sim.defenders].sort((a, b) => a.level - b.level || threat(b.lane) - threat(a.lane));
  // Keep volts in reserve for repairs and energy drinks.
  const spare = sim.volts - 300;
  for (const d of order) if ((sim.upgradeCost(d.id, d.level) ?? Infinity) <= spare && sim.upgrade(d.lane, d.col)) return;
  if (spare > 900) sim.upgradeEnergy();
}

const CAP = 200;
const games = Number(process.argv[2] ?? 12);
for (const upgrades of [false, true]) {
  const waves: number[] = [];
  let dozers = 0;
  for (let g = 0; g < games; g++) {
    const sim = new Sim({ ...LEVELS[LEVELS.length - 1], startVolts: 4000 }, g * 7919 + 1);
    let next = 0;
    while (!sim.over && sim.wave < CAP) {
      for (const e of sim.step(1 / 30)) if (e.t === 'lose' && e.e.id === 'bulldozer') dozers++;
      if (sim.time >= next) { think(sim, upgrades); next = sim.time + 0.5; }
    }
    waves.push(sim.wave);
  }
  waves.sort((a, b) => a - b);
  const at = (q: number) => waves[Math.floor(q * (games - 1))];
  console.log(`${upgrades ? 'with   ' : 'without'} upgrades: worst ${at(0)}, quarter ${at(0.25)}, middle ${at(0.5)}, best ${at(1)} (stops at ${CAP}). Lost to a bulldozer: ${dozers} of ${games}`);
}
if (LANES !== 5) throw new Error('LANE_PLAN assumes five lanes');
