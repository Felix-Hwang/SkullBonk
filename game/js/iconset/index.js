import { PALETTE } from './palette.js';
import items from './items.js';
import monsters from './monsters.js';
import stats from './stats.js';
import ui from './ui.js';
import weapons from './weapons.js';

export const SPRITES = { ...ui, ...weapons, ...items, ...stats, ...monsters };
export { PALETTE };
