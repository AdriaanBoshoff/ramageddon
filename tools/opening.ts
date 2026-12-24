// Usage: npm run opening [games]. How stressful are the first two minutes for a slow, new player?
// The bot reacts only every 2.5 s here. "close call" is an enemy in the left third of the lawn.
import { LEVELS } from '../src/sim/data.ts';
import { Sim } from '../src/sim/sim.ts';
import { botThink } from '../src/sim/bot.ts';

const games = Number(process.argv[2] ?? 60);
for (const level of LEVELS) {
  let first = 0, waves = 0, foes = 0, close = 0, vacuums = 0, lost = 0, hats = 0, hatGames = 0, wins = 0;
  for (let g = 0; g < games; g++) {
    const sim = new Sim(level, g * 7919 + 1);
    let next = 0, seen = false, hat = false, near = false, ticks = 0, sum = 0, released = 0;
    while (!sim.over && sim.time < 900) {
      const early = sim.time < 120;
      for (const e of sim.step(1 / 30)) {
        if (e.t === 'spawn' && !seen) { seen = true; first += sim.time; }
        if (e.t === 'spawn' && e.e.id === 'hardhat' && !hat) { hat = true; hats += sim.time; hatGames++; }
        if (e.t === 'vacuum' && early) vacuums++;
      }
      if (early) { ticks++; sum += sim.enemies.length; near ||= sim.enemies.some((e) => e.air <= 0 && e.x < 3); released = sim.wave; }
      if (sim.time >= next) { botThink(sim); next = sim.time + 2.5; }
    }
    if (sim.time < 120 && sim.over === 'lose') lost++;
    if (sim.over === 'win') wins++;
    waves += released;
    foes += sum / Math.max(1, ticks); close += Number(near);
  }
  const avg = (n: number) => (n / games).toFixed(1);
  console.log(`${level.id} ${level.name.padEnd(17)} first enemy ${avg(first)}s  first hard hat ${hatGames ? (hats / hatGames).toFixed(0) + 's' : '-'}  waves by 2:00 ${avg(waves)}  enemies on lawn ${avg(foes)}  close call ${((close / games) * 100).toFixed(0)}%  vacuums ${avg(vacuums)}  slow player wins ${((wins / games) * 100).toFixed(0)}%`);
}
