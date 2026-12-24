import assert from 'node:assert/strict';
import test from 'node:test';
import { DEFENDERS, ENEMIES, LANES, LEVELS } from '../src/sim/data.ts';
import type { DefenderId, EnemyId, LevelDef } from '../src/sim/data.ts';
import { Sim } from '../src/sim/sim.ts';
import type { Enemy, SimEvent } from '../src/sim/sim.ts';
import { botThink } from '../src/sim/bot.ts';

const lab: LevelDef = { ...LEVELS[7], startVolts: 9999, waves: Infinity };
const make = () => new Sim(lab, 42);
const spawn = (s: Sim, id: EnemyId, lane: number, x: number) => (s as unknown as { spawn(i: EnemyId, l: number, w: number, x: number): Enemy }).spawn(id, lane, 0, x);
const run = (s: Sim, seconds: number): SimEvent[] => { const all: SimEvent[] = []; for (let i = 0; i < seconds * 60; i++) all.push(...s.step(1 / 60)); return all; };
const put = (s: Sim, id: DefenderId, lane: number, col: number) => { s.cooldown[id] = 0; assert.ok(s.place(id, lane, col), `place ${id}`); };

test('placing costs volts, starts the recharge and blocks the cell', () => {
  const s = make();
  assert.ok(s.place('mouse', 1, 1));
  assert.equal(s.volts, 9899);
  assert.equal(s.place('mouse', 1, 2), false, 'recharging');
  s.cooldown.psu = 0;
  assert.equal(s.place('psu', 1, 1), false, 'occupied');
});

test('a mouse only shoots its own lane', () => {
  const s = make(); put(s, 'mouse', 2, 0);
  const other = spawn(s, 'investor', 1, 7);
  run(s, 6); assert.equal(other.hp, 200);
  const same = spawn(s, 'investor', 2, 7);
  run(s, 5); assert.ok(same.hp < 200);
});

test('a keyboard hits three lanes', () => {
  const s = make(); put(s, 'keyboard', 2, 0);
  const foes = [1, 2, 3].map((l) => spawn(s, 'investor', l, 6));
  run(s, 5); assert.ok(foes.every((f) => f.hp < 200));
});

test('coolant slows an enemy', () => {
  const s = make(); const e = spawn(s, 'investor', 0, 7); put(s, 'aio', 0, 0);
  run(s, 4); assert.ok(e.slow > 0);
});

test('the ray tracer hits everyone in its lane', () => {
  const s = make(); put(s, 'gpu', 0, 0);
  const foes = [5, 6, 7].map((x) => spawn(s, 'investor', 0, x));
  run(s, 2); assert.ok(foes.every((f) => f.hp === 140));
});

test('a blue screen needs time to boot, then kills once', () => {
  const s = make(); put(s, 'bsod', 0, 3);
  run(s, 12.1);
  spawn(s, 'vault', 0, 4);
  const ev = run(s, 3);
  assert.ok(ev.some((e) => e.t === 'enemyDead') && !s.at(0, 3));
});

test('an energy drink clears a 3x3 area and nothing else', () => {
  const s = make();
  const near = spawn(s, 'investor', 1, 4.5), far = spawn(s, 'investor', 4, 4.5);
  put(s, 'energy', 2, 4); run(s, 1.5);
  assert.ok(near.hp <= 0 && far.hp === 200);
});

test('armour breaks before health', () => {
  const s = make(); put(s, 'gpu', 0, 0); const e = spawn(s, 'hardhat', 0, 8.5);
  const ev = run(s, 21);
  assert.ok(ev.some((o) => o.t === 'armorOff')); assert.ok(e.armor === 0);
});

test('the robot vacuum saves a lane once, then the RAM is lost', () => {
  const s = make(); spawn(s, 'investor', 0, 0.2);
  assert.ok(run(s, 8).some((e) => e.t === 'vacuum')); assert.equal(s.over, null);
  spawn(s, 'investor', 0, 0.2); run(s, 8); assert.equal(s.over, 'lose');
});

test('parachutists cannot be hit in the air', () => {
  const s = make(); put(s, 'gpu', 0, 0); const e = spawn(s, 'parachute', 0, 0);
  run(s, 3); assert.equal(e.hp, 240); run(s, 4); assert.ok(e.hp < 240);
});

test('a bulldozer flattens a wall at once', () => {
  const s = make(); put(s, 'heatsink', 0, 5); spawn(s, 'bulldozer', 0, 6.2);
  run(s, 3); assert.equal(s.at(0, 5), undefined);
});

test('a blue screen destroys a bulldozer', () => {
  const s = make(); put(s, 'bsod', 0, 3); run(s, 12.1);
  const e = spawn(s, 'bulldozer', 0, 4.4); run(s, 4);
  assert.ok(e.hp <= 0 && !s.at(0, 3));
});

test('an upgrade costs volts, repairs, and stops at level 3', () => {
  const s = make(); put(s, 'mouse', 0, 0); const d = s.at(0, 0)!; d.hp = 10;
  const before = s.volts;
  assert.ok(s.upgrade(0, 0)); assert.equal(before - s.volts, 125); assert.equal(d.hp, d.maxHp); assert.equal(d.level, 2);
  assert.ok(s.upgrade(0, 0)); assert.equal(s.upgrade(0, 0), false); assert.equal(s.upgrade(1, 1), false);
  s.volts = 0; assert.equal(s.upgradeEnergy(), false, 'no volts');
});

test('every weapon hits harder at each level', () => {
  for (const id of ['mouse', 'aio', 'gpu', 'keyboard'] as const) {
    const dealt = [1, 2, 3].map((level) => {
      const s = make(); put(s, id, 0, 0); for (let l = 1; l < level; l++) assert.ok(s.upgrade(0, 0));
      const e = spawn(s, 'boss', 0, 8); run(s, 8); return ENEMIES.boss.hp - e.hp;
    });
    assert.ok(dealt[0] > 0 && dealt[1] > dealt[0] && dealt[2] > dealt[1], `${id} ${dealt}`);
  }
});

test('an upgraded wall holds a bulldozer back for a while', () => {
  const s = make(); put(s, 'heatsink', 0, 5); assert.ok(s.upgrade(0, 5));
  const e = spawn(s, 'bulldozer', 0, 6.2);
  run(s, 5); assert.ok(s.at(0, 5) && e.x > 5.5); run(s, 6); assert.equal(s.at(0, 5), undefined);
});

test('a level 3 blue screen reboots after it goes off', () => {
  const s = make(); put(s, 'bsod', 0, 3); s.upgrade(0, 3); s.upgrade(0, 3); run(s, 12.1);
  spawn(s, 'vault', 0, 4); assert.ok(run(s, 3).some((e) => e.t === 'enemyDead'));
  const d = s.at(0, 3)!; assert.equal(d.armed, false); run(s, 12); assert.equal(d.armed, true);
});

test('level 3 coolant splashes, a level 3 energy drink reaches 5x5', () => {
  const s = make(); const foes = [6, 6.4].map((x) => spawn(s, 'vault', 0, x)); put(s, 'aio', 0, 0); s.upgrade(0, 0); s.upgrade(0, 0);
  run(s, 2.5); assert.ok(foes.every((f) => f.slow > 0));
  const b = make(); assert.ok(b.upgradeEnergy() && b.upgradeEnergy() && !b.upgradeEnergy());
  const far = spawn(b, 'vault', 4, 6.3); put(b, 'energy', 2, 4); run(b, 1.5); assert.ok(far.hp <= 0);
});

test('a price hike also applies to upgrades', () => {
  const s = make(); s.hike = 5; assert.equal(s.upgradeCost('gpu', 1), 450);
});

test('enemies only get tougher late in endless mode', () => {
  const hp = (level: LevelDef, wave: number) => (new Sim(level, 1) as unknown as { spawn(i: EnemyId, l: number, w: number): Enemy }).spawn('vault', 0, wave).hp;
  assert.equal(hp(lab, 29), 200); assert.ok(hp(lab, 60) > hp(lab, 30) && hp(lab, 30) > 200); assert.equal(hp(LEVELS[5], 60), 200);
});

test('Jensen Wrong raises prices, and they drop again', () => {
  const s = make(); const e = spawn(s, 'jensen', 2, 9);
  assert.ok(run(s, 9.5).some((o) => o.t === 'priceHike'));
  assert.equal(s.cost('mouse'), 150);
  s.enemies = s.enemies.filter((o) => o !== e); run(s, 8); assert.equal(s.cost('mouse'), 100);
});

test('Mark Zuckerborg cannot be hit while he is a hologram', () => {
  const s = make(); const e = spawn(s, 'zuck', 0, 9);
  const ev = run(s, 9.1); assert.ok(ev.some((o) => o.t === 'hologram') && e.ghost > 0);
  const hp = e.hp; put(s, 'gpu', 0, 0); run(s, 2); assert.equal(e.hp, hp);
  run(s, 6); assert.ok(e.hp < hp);
});

test('Elon Tusk warns before a rocket lands, and a wall survives it', () => {
  const s = make(); put(s, 'heatsink', 4, 0); spawn(s, 'tusk', 0, 9);
  assert.ok(run(s, 9.1).some((o) => o.t === 'launch')); assert.equal(s.at(4, 0)!.hp, 3600);
  assert.ok(run(s, 3.1).some((o) => o.t === 'strike')); assert.equal(s.at(4, 0)!.hp, 2400);
});

test('Ram Altman drains volts but never below zero', () => {
  const s = make(); spawn(s, 'boss', 2, 9); s.volts = 10; s.drops = [];
  assert.ok(run(s, 9.5).some((o) => o.t === 'drain')); assert.equal(s.volts, 0);
});

test('endless wave five counts once on release, after the warning', () => {
  const s = make();
  const waves: number[] = [];
  let warnedAt = -1;
  for (let tick = 0; tick < 150 * 60 && s.wave < 5; tick++) {
    for (const e of s.step(1 / 60)) {
      if (e.t === 'waveWarning') {
        assert.equal(s.wave, 4);
        assert.equal(e.final, false);
        warnedAt = s.time;
      }
      if (e.t === 'wave') waves.push(e.number);
    }
    if (tick % 36 === 0) botThink(s);
  }
  assert.deepEqual(waves, [1, 2, 3, 4, 5]);
  assert.ok(warnedAt > 0 && Math.abs(s.time - warnedAt - 4) < 0.02);
});

test('the opening leaves time to build, even for a player who kills quickly', () => {
  for (const level of LEVELS) {
    const s = new Sim(level, 3); const at: number[] = []; let hat = Infinity;
    for (let i = 0; i < 130 * 60; i++) for (const e of s.step(1 / 60)) {
      if (e.t === 'wave') at.push(s.time);
      if (e.t === 'spawn') { if (e.e.id === 'hardhat') hat = Math.min(hat, s.time); e.e.hp = e.e.armor = 0; s.enemies = []; }
    }
    assert.ok(at[1] - at[0] > 20 && at[2] - at[1] > 18, `${level.name}: ${at}`); assert.ok(hat > 85, `${level.name}: hard hat at ${hat}`);
  }
});

test('same seed, same game', () => {
  const play = () => { const s = new Sim(LEVELS[4], 5); for (let i = 0; i < 6000; i++) { s.step(1 / 60); if (i % 40 === 0) botThink(s); } return JSON.stringify([s.volts, s.kills, s.enemies]); };
  assert.equal(play(), play());
});

test('every story level can be won, and every card is unlocked in order', () => {
  const owned: DefenderId[] = ['psu', 'mouse'];
  for (const level of LEVELS.filter((l) => !l.endless)) {
    assert.deepEqual([...level.cards].sort(), [...owned].sort(), level.name);
    if (level.unlock) owned.push(level.unlock);
    let won = false;
    for (let seed = 1; seed <= 40 && !won; seed++) {
      const s = new Sim(level, seed);
      for (let i = 0; !s.over && i < 40000; i++) { s.step(1 / 30); if (i % 18 === 0) botThink(s); }
      won = s.over === 'win';
    }
    assert.ok(won, `${level.name} was never won`);
  }
  assert.equal(owned.length, Object.keys(DEFENDERS).length); assert.equal(LANES, 5);
});
