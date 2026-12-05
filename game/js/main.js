import { loadAssets } from './assets.js';
import { initBench } from './bench.js';
import { createBoss } from './boss.js';
import { createEnemies } from './enemies.js';
import { $, dmgBudget, fmt, hideBossBar, setBossHp, showBanner, showBossBar, tickBanner, updateDmg, updateHud } from './hud.js';
import { initInput, input, isTouch, readMove } from './input.js';
import { createPickups } from './pickups.js';
import { createPlayer } from './player.js';
import { createView, followCamera } from './scene.js';
import { resetState, S, U } from './state.js';
import { showLevelUp } from './upgrades.js';
import { createWeapons } from './weapons.js';

const MEAT_CHANCE = 0.004;

if (isTouch) {
  document.body.classList.add('touch');
  $('keys').textContent = '왼쪽 드래그 이동 · 오른쪽 드래그 카메라 · JUMP 버튼 점프 (이중 점프)';
}
const canvas = $('c');
const view = createView(canvas, isTouch ? 540 : 720, !isTouch);
initInput(canvas, $('joy'), $('knob'), $('jump'));

const A = await loadAssets(p => { $('startBtn').textContent = `불러오는 중… ${Math.round(p * 100)}%`; });
const map = A.mapData;
const groundAt = map.groundAt;
const half = map.meta.half;
view.scene.add(A.map.scene);
const player = createPlayer(A.skeleton, view.scene);
const enemies = createEnemies(A.vat, view.scene, half);
enemies.cap = isTouch ? 400 : 1000;
const boss = createBoss(A.king, view.scene);
const pickups = createPickups(view.scene, A.pickups.scene);
const weapons = createWeapons(view.scene, A.pickups.scene, enemies, boss);
input.onJump = () => player.jump(S);
initBench({ S, enemies, view });

function reset() {
  resetState();
  enemies.clear(); pickups.clear(); weapons.clear(); boss.clear();
  hideBossBar();
  input.camYaw = 0;
  updateHud(S);
}

function hurtPlayer(dmg, inv) {
  if (S.inv > 0 || S.god) return;
  S.hp -= dmg;
  S.inv = inv;
  player.playOverlay('Hit', 0.3);
}

function onEnemyDeath(x, z, type) {
  S.kills++;
  pickups.dropGem(S, x, z, type === 2 ? 3 : 1, groundAt);
  if (Math.random() < MEAT_CHANCE) pickups.dropMeat(x, z, groundAt);
}

function updateBoss(dt) {
  if (S.t >= S.nextBoss && boss.state === 'gone') {
    boss.spawn(S, half - 12);
    S.nextBoss += 120;
    showBossBar('고블린 킹' + (boss.n > 1 ? ' #' + boss.n : ''));
    showBanner('보스 등장!');
  }
  boss.update(dt, S, groundAt, d => hurtPlayer(d, 0.8));
  if (boss.on && boss.hp <= 0) {
    boss.kill();
    S.kills++;
    hideBossBar();
    for (let i = 0; i < 30; i++) pickups.dropGem(S, boss.x + (Math.random() - 0.5) * 4, boss.z + (Math.random() - 0.5) * 4, 3, groundAt);
    for (let i = 0; i < 3; i++) pickups.dropMeat(boss.x + (Math.random() - 0.5) * 3, boss.z + (Math.random() - 0.5) * 3, groundAt);
    showBanner('보스 처치!');
  }
  if (boss.on) setBossHp(boss.hp / boss.max);
}

function checkLevelAndDeath() {
  if (S.xp >= S.next) {
    S.xp -= S.next; S.lvl++; S.next = Math.floor(6 + S.lvl * 4.5);
    S.paused = true;
    showLevelUp(() => { S.paused = false; updateHud(S); });
  }
  if (S.hp <= 0 && !S.dead) {
    S.dead = true; S.paused = true;
    $('overStats').textContent = `생존 시간 ${fmt(S.t)} · 레벨 ${S.lvl} · 처치 ${S.kills}`;
    $('over').classList.remove('hidden');
  }
}

function update(dt) {
  S.t += dt;
  dmgBudget.n = 6;
  player.move(dt, S, U, readMove(dt), input.camYaw, map);
  enemies.spawnTick(dt, S);
  enemies.update(dt, S, groundAt, d => hurtPlayer(d, 0.45));
  updateBoss(dt);
  const thrown = weapons.update(dt, S, U, groundAt);
  if (thrown !== null) {
    player.playOverlay('Throw', Math.min(0.4, 0.9 / U.rate));
    if (!player.moving) player.turnTo(S, thrown, 0.6);
  }
  enemies.reap(onEnemyDeath);
  pickups.update(dt, S, U);
  checkLevelAndDeath();
  tickBanner(dt);
}

function sync(dt, now) {
  const animDt = S.paused ? 0 : dt;
  player.sync(animDt, S, now, groundAt);
  enemies.sync(S.t, S);
  boss.sync(animDt, S);
  pickups.sync(now * 0.001);
  weapons.sync(animDt, now * 0.001, S, U, groundAt);
  followCamera(view.camera, S, input.camYaw, dt, groundAt);
}

let last = performance.now(), fpsAcc = 0, fpsN = 0, msAvg = 0;
function showStats(dt, work) {
  fpsAcc += dt; fpsN++; msAvg = msAvg * 0.9 + work * 0.1;
  if (fpsAcc < 0.5) return;
  const r = view.renderer;
  $('stats').innerHTML = `FPS ${Math.round(fpsN / fpsAcc)}<br>CPU+GPU ${msAvg.toFixed(1)}ms<br>ENEMY ${enemies.count}/${enemies.cap}<br>KILL ${S.kills}<br>RES ${r.domElement.width}x${r.domElement.height}`;
  fpsAcc = 0; fpsN = 0;
}

function loop(now) {
  requestAnimationFrame(loop);
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  const t0 = performance.now();
  if (!S.paused) { update(dt); updateHud(S); }
  sync(dt, now);
  view.renderer.render(view.scene, view.camera);
  updateDmg(S.paused ? 0 : dt, view.camera);
  showStats(dt, performance.now() - t0);
}

function begin() {
  S.paused = false;
  last = performance.now();
}

$('startBtn').onclick = () => {
  $('start').classList.add('hidden');
  begin();
  $('hint').textContent = isTouch ? '' : '마우스 드래그로 카메라 회전';
  setTimeout(() => { $('hint').textContent = ''; }, 5000);
};
$('retryBtn').onclick = () => { $('over').classList.add('hidden'); reset(); begin(); };

reset();
$('startBtn').disabled = false;
$('startBtn').textContent = '게임 시작';
requestAnimationFrame(loop);
