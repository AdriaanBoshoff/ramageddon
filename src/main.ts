import Phaser from 'phaser';
import '@fontsource/lilita-one/latin-400.css';
import '@fontsource/nunito/latin-800.css';
import { BootScene } from './scenes/boot.ts';
import { MenuScene } from './scenes/menu.ts';
import { GameScene } from './scenes/game.ts';

// Canvas text does not wait for web fonts, so load them before the first scene starts.
await Promise.all([document.fonts.load('40px "Lilita One"'), document.fonts.load('800 24px "Nunito"')]);

const game = new Phaser.Game({
  type: Phaser.WEBGL,
  parent: 'game',
  width: 1920,
  height: 1080,
  backgroundColor: '#0c0f14',
  scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
  disableContextMenu: true,
  scene: [BootScene, MenuScene, GameScene],
});
if (import.meta.env.DEV) (window as unknown as { game: Phaser.Game }).game = game;
