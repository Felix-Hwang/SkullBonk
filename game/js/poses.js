import { fx } from './fx/index.js';
import { COLORS, gemSparkle } from './fx/presets.js';

export const POSE_CHANCE = 0.15;
export const POSE_NAMES = ['Pose1', 'Pose2', 'Pose3', 'Pose4', 'Pose5', 'Pose6'];

let last = -1;

// The double jump shows one of the showy poses now and then, never the same one twice in a row.
export function rollPose(chance = POSE_CHANCE) {
  if (Math.random() >= chance) return -1;
  let i;
  do i = Math.floor(Math.random() * POSE_NAMES.length); while (i === last);
  last = i;
  return i;
}

export function poseSparkle(x, y, z) {
  if (fx.q < 0.6) return;
  for (let k = 0; k < 4; k++) gemSparkle(x, y + 1, z, COLORS.gold);
}
