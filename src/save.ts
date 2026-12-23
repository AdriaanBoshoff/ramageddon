const KEY = 'gvm-save-v1';
export interface Save { level: number; bestWave: number; muted: boolean }

function read(): Save {
  const fresh: Save = { level: 1, bestWave: 0, muted: false };
  try { return { ...fresh, ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }; } catch { return fresh; }
}
export const save: Save = read();
if (new URLSearchParams(location.search).has('unlock')) save.level = 8;

export function store(change: Partial<Save>): void {
  Object.assign(save, change);
  try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* private mode: play without saving */ }
}
