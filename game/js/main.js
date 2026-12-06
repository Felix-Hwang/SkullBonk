import { loadAssets } from './assets.js';
import { initBench } from './bench.js';
import { createBoss } from './boss.js';
import { createChests } from './chests.js';
import { updateChestArrows } from './chestui.js';
import { resetCombat, tickCombat } from './combat.js';
import { clearDmgNums, initDmgNums, resetDmgBudget, updateDmgNums } from './dmgnums.js';
import { createEnemies } from './enemies/index.js';
import { createShots } from './enemies/shots.js';
import { createEvents } from './events.js';
import { createFlow } from './flow.js';
import { createAmbient } from './fx/ambient.js';
import { clearFx, fx, initFx, updateFx } from './fx/index.js';
import { createPost } from './fx/post.js';
import { initFireworkBurst, resetFrameBudgets } from './fx/presets.js';
import { resetShake } from './fx/shake.js';
import { resetTime, tickTime } from './fx/time.js';
import { $, hideBossBar, showBanner, tickBanner, updateCombo, updateHud } from './hud.js';
import { initInput, input, isTouch, readMove } from './input.js';
import { renderInventory } from './inventory.js';
import { applyMeta, bankSouls, soulsFor } from './meta.js';
import { initMetaUi, refreshSouls } from './metaui.js';
import { createMinimap } from './minimap.js';
import { createPickups } from './pickups.js';
import { createPlayer } from './player.js';
import { showResults } from './results.js';
import { createView, followCamera, snapCamera } from './scene.js';
import { initSettingsUi } from './settingsui.js';
import { qualityPreset } from './settings.js';
import { resetState, S, U } from './state.js';
import { applyWater } from './water.js';
import { createArsenal } from './weapons/index.js';

if (isTouch) {
  document.body.classList.add('touch');
  $('keys').textContent = '왼쪽 드래그 이동 · 오른쪽 드래그 카메라 · JUMP 버튼 점프';
}
const canvas = $('c');
const view = createView(canvas, isTouch ? 540 : 720, !isTouch);
const quality = qualityPreset(isTouch);
initInput(canvas, $('joy'), $('knob'), $('jump'));
initDmgNums($('dmgs'));

const A = await loadAssets(p => { $('startBtn').textContent = `불러오는 중… ${Math.round(p * 100)}%`; });
const map = A.mapData, groundAt = map.groundAt;
view.scene.add(A.map.scene);
const tickWater = applyWater(A.map.scene);

initFx(view.scene, view.camera, groundAt, quality.fx);
initFireworkBurst();
view.post = createPost(view.renderer, view.scene, view.camera, quality.bloom, view.antialias ? 4 : 0);
fx.post = view.post;
view.resize();

const model = (name, fallback) => A.pickups.scene.getObjectByName(name) ?? A.pickups.scene.getObjectByName(fallback);
const w = {
  map,
  player: createPlayer(A.skeleton, view.scene),
  enemies: createEnemies(A.vats, view.scene, map),
  shots: createShots(view.scene, model('dullahan_head', 'guard_skull')),
  boss: createBoss(A.king, view.scene),
  pickups: createPickups(view.scene, A.pickups.scene),
};
w.enemies.cap = isTouch ? 400 : 1000;
w.weapons = createArsenal({ scene: view.scene, model, enemies: w.enemies, boss: w.boss, map, S, U });
const flow = createFlow(w, endRun);
w.chests = createChests(view.scene, model('chest'), map, c => flow.openChest(c));
w.events = createEvents(view.scene, map, w.enemies, {
  heal: amount => flow.heal(amount),
  bless: s => flow.openChest({ x: s.x, y: s.y, z: s.z }),
  challengeDone: s => { w.chests.drop(s.x + 1.5, s.z); w.chests.drop(s.x - 1.5, s.z); },
});
input.onJump = () => w.player.jump(S, U);
const minimap = createMinimap($('mm'), $('mmName'), map);
const ambient = createAmbient(view, quality.ambient);
initBench({ S, U, w, view, flow });
initSettingsUi(view, isTouch);
initMetaUi();
window.__sb = { S, U, w, step: (n, ms = 16) => { for (let i = 0; i < n; i++) frame(last + ms); } };

function reset() {
  resetState();
  applyMeta(S, U);
  resetCombat(); resetTime(); resetShake(); clearFx(); clearDmgNums();
  for (const k of ['enemies', 'pickups', 'weapons', 'boss', 'shots', 'chests', 'events']) w[k].clear();
  hideBossBar();
  input.camYaw = 0;
  snapCamera(S);
  renderInventory(S);
  flow.discoverWeapons();
  updateHud(S);
}

function endRun(won) {
  S.paused = true;
  const souls = soulsFor(S);
  bankSouls(souls);
  refreshSouls();
  showResults(S, won, souls);
}

function trackRegion() {
  const region = map.regionAt(S.x, S.z);
  const id = region?.id ?? null;
  if (id === S.region) return;
  S.region = id;
  if (region) showBanner(region.name);
}

function update(dt) {
  S.t += dt;
  trackRegion();
  w.player.move(dt, S, U, readMove(dt), input.camYaw, map);
  w.enemies.spawnTick(dt, S);
  w.enemies.update(dt, S, flow.enemyHurt, w.shots);
  w.shots.update(dt, S, groundAt, flow.enemyHurt);
  const thrown = w.weapons.update(dt, groundAt);
  if (thrown !== null) {
    w.player.playOverlay('Throw', Math.min(0.4, 0.9 / U.rate));
    if (!w.player.moving) w.player.turnTo(S, thrown, 0.6);
  }
  w.enemies.reap(flow.onEnemyDeath, flow.onRevive);
  w.pickups.update(dt, S, U, groundAt);
  w.chests.update(dt, S);
  w.events.update(dt, S);
  flow.update(dt);
  tickCombat(dt);
}

function sync(gameDt, realDt, now) {
  const animDt = S.paused ? 0 : gameDt, time = now * 0.001;
  w.player.sync(animDt, S, now, groundAt);
  w.enemies.sync(S.t, S);
  w.boss.sync(animDt, S);
  w.shots.sync(time);
  w.pickups.sync(time);
  w.chests.sync(time);
  w.events.sync(time);
  w.weapons.sync(animDt, time);
  tickWater(time);
  followCamera(view.camera, S, input.camYaw, input.zoom, realDt, groundAt);
}

let last = performance.now(), fpsAcc = 0, fpsN = 0, msAvg = 0;
function showStats(dt, work) {
  fpsAcc += dt; fpsN++; msAvg = msAvg * 0.9 + work * 0.1;
  if (fpsAcc < 0.5) return;
  const r = view.renderer;
  $('stats').innerHTML = `FPS ${Math.round(fpsN / fpsAcc)}<br>CPU+GPU ${msAvg.toFixed(1)}ms<br>ENEMY ${w.enemies.count}/${w.enemies.cap}<br>KILL ${S.kills}<br>RES ${r.domElement.width}x${r.domElement.height}`;
  fpsAcc = 0; fpsN = 0;
}

function loop(now) {
  requestAnimationFrame(loop);
  frame(now);
}

function frame(now) {
  const realDt = Math.max(0, Math.min(0.05, (now - last) / 1000));
  last = now;
  const t0 = performance.now();
  const T = tickTime(realDt);
  resetFrameBudgets(); resetDmgBudget();
  if (!S.paused) { update(T.game); updateHud(S); }
  if (!S.dead) flow.checkLevel(realDt);
  updateCombo(S, S.paused ? 0 : realDt);
  tickBanner(realDt);
  sync(T.game, realDt, now);
  ambient.update(realDt, S);
  updateFx(T.fx, view.camera, view.height);
  view.post.update(realDt, now * 0.001);
  view.post.render();
  updateDmgNums(S.paused ? 0 : realDt, view.camera);
  updateChestArrows(w.chests.list, view.camera);
  minimap.update(realDt, S, w);
  showStats(realDt, performance.now() - t0);
}

function begin() {
  S.paused = false;
  last = performance.now();
}

$('startBtn').onclick = () => {
  $('start').classList.add('hidden');
  reset();
  begin();
  $('hint').textContent = isTouch ? '' : '마우스 드래그로 카메라 회전 · 휠로 줌';
  setTimeout(() => { $('hint').textContent = ''; }, 5000);
};
$('retryBtn').onclick = () => { $('over').classList.add('hidden'); reset(); begin(); };
$('continueBtn').onclick = () => { $('over').classList.add('hidden'); S.endless = true; S.won = false; begin(); };
$('menuBtn').onclick = () => { $('over').classList.add('hidden'); $('start').classList.remove('hidden'); refreshSouls(); };

reset();
$('startBtn').disabled = false;
$('startBtn').textContent = '게임 시작';
requestAnimationFrame(loop);
