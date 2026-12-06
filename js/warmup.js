// Draws every object once during boot so geometry, textures and shader variants reach the GPU before the first run:
// culled map chunks and empty instanced meshes would otherwise upload on first sight and stall the first seconds.
function liftCulling(scene) {
  const saved = [];
  scene.traverse(o => {
    if (!o.isMesh && !o.isPoints) return;
    saved.push({ o, culled: o.frustumCulled, count: o.isInstancedMesh ? o.count : 0 });
    o.frustumCulled = false;
    if (o.isInstancedMesh && o.count === 0) o.count = 1;
  });
  return () => saved.forEach(({ o, culled, count }) => {
    o.frustumCulled = culled;
    if (o.isInstancedMesh) o.count = count;
  });
}

export function uploadEverything(view, frames = 2) {
  const restore = liftCulling(view.scene);
  try {
    for (let i = 0; i < frames; i++) { view.post.update(0, 0); view.post.render(); }
    view.renderer.getContext().finish();
  } finally {
    restore();
  }
}
