// Usage: npm run balance [games per level] [level ids]. Plays every level with the bot and prints a table.
import { LEVELS } from '../src/sim/data.ts';
import { Sim } from '../src/sim/sim.ts';
import { botThink } from '../src/sim/bot.ts';

const games = Number(process.argv[2] ?? 40);
const only = process.argv[3]?.split(',').map(Number); // optional: level ids, such as 4,6
for (const level of LEVELS.filter((l) => !only || only.includes(l.id))) {
  let wins = 0, time = 0, vac = 0, waves = 0, kills = 0;
  for (let g = 0; g < games; g++) {
    const sim = new Sim(level, g * 7919 + 1);
    let next = 0;
    while (!sim.over && sim.time < 1500) {
      sim.step(1 / 30);
      if (sim.time >= next) { botThink(sim); next = sim.time + 0.6; }
    }
    if (sim.over === 'win') wins++;
    time += sim.time; waves += sim.wave; kills += sim.kills;
    vac += sim.vacuums.filter((v) => v.state !== 'ready').length;
  }
  console.log(`${level.id} ${level.name.padEnd(18)} win ${((wins / games) * 100).toFixed(0).padStart(3)}%  time ${(time / games / 60).toFixed(1)}min  waves ${(waves / games).toFixed(1)}  vacuums used ${(vac / games).toFixed(1)}  kills ${(kills / games).toFixed(0)}`);
}
