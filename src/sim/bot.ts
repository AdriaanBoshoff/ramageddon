// A deliberately average player, used to check that every level can be won and is not trivial.
import { COLS, DEFENDERS, ENEMIES, LANES } from './data.ts';
import type { DefenderId } from './data.ts';
import type { Sim } from './sim.ts';

export function botThink(sim: Sim): void {
  for (const v of [...sim.drops]) if (v.life < (v.sky ? 11 : 9.5)) sim.collect(v.uid);
  const has = (id: DefenderId) => sim.level.cards.includes(id);
  const count = (id: DefenderId) => sim.defenders.filter((d) => d.id === id).length;
  const foes = sim.enemies.filter((e) => e.air <= 0);

  const threat = Array.from({ length: LANES }, (_, lane) =>
    foes.filter((e) => Math.abs(e.lane - lane) <= (ENEMIES[e.id].laneReach ?? 0)).reduce((s, e) => s + e.hp + e.armor, 0));
  const power = Array.from({ length: LANES }, (_, lane) =>
    sim.defenders.reduce((s, d) => {
      const def = DEFENDERS[d.id];
      if (def.shoot?.lanes.some((o) => d.lane + o === lane)) return s + 1;
      return def.beam && d.lane === lane ? s + 1.5 : s;
    }, 0));

  // Emergency buttons first.
  if (has('energy') && sim.canAfford('energy')) {
    for (const e of foes) {
      const near = foes.filter((o) => Math.abs(o.lane - e.lane) <= 1 && Math.abs(o.x - e.x) < 1.4);
      const worth = near.reduce((s, o) => s + o.hp + o.armor, 0);
      if (worth < 1300 || e.x > COLS) continue;
      for (const col of [Math.floor(e.x), Math.floor(e.x) - 1]) if (sim.place('energy', e.lane, col)) return;
    }
  }
  const urgent = foes.filter((e) => e.x < 5 && !ENEMIES[e.id].boss).sort((a, b) => a.x - b.x);
  for (const e of urgent) {
    const col = Math.floor(e.x) - 1;
    if (has('heatsink') && !ENEMIES[e.id].crush && col >= 2 && !sim.at(e.lane, col) && sim.place('heatsink', e.lane, col)) return;
  }
  if (has('bsod')) {
    for (const e of foes) if (e.hp + e.armor > 400 && e.x > 6 && sim.place('bsod', e.lane, Math.max(2, Math.floor(e.x - 3)))) return;
  }

  // Economy, unless a lane under attack has no gun.
  const naked = threat.findIndex((t, lane) => t > 0 && power[lane] === 0);
  if (naked < 0 && count('psu') < 9 && sim.canAfford('psu')) {
    for (let i = 0; i < LANES * 2; i++) if (sim.place('psu', [2, 1, 3, 0, 4][i % LANES], Math.floor(i / LANES))) return;
  }
  if (naked < 0 && count('psu') < 5) return;

  const need = threat.map((t, lane) => ({ lane, score: (t + 150) / (power[lane] + 0.35) })).sort((a, b) => b.score - a.score);
  for (const { lane } of need) {
    const options: DefenderId[] = [];
    if (has('keyboard') && power[lane] >= 2) options.push('keyboard');
    if (has('gpu') && power[lane] >= 1) options.push('gpu');
    if (has('aio') && !sim.defenders.some((d) => d.id === 'aio' && d.lane === lane) && power[lane] >= 1) options.push('aio');
    options.push('mouse');
    for (const id of options) for (let col = 2; col < 7; col++) if (!sim.at(lane, col) && sim.place(id, lane, col)) return;
    // The lane is as full as it gets, so make its weakest gun better.
    const guns = sim.defenders.filter((d) => d.lane === lane && (DEFENDERS[d.id].shoot || DEFENDERS[d.id].beam)).sort((a, b) => a.level - b.level);
    if (guns.length >= 4 && guns.some((d) => sim.upgrade(d.lane, d.col))) return;
    if (threat[lane] > 0) break;
  }
}
