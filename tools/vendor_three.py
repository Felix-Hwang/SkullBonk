"""Copies the three.js build and the addons the game and the asset viewer import into vendor/three/, so no code loads from a CDN.

Downloads the npm tarball, then follows relative imports from ADDONS to copy only the files that are needed.
Usage: uv run tools/vendor_three.py
"""
import io
import re
import shutil
import tarfile
import urllib.request
from pathlib import Path

VERSION = "0.170.0"
TARBALL = f"https://registry.npmjs.org/three/-/three-{VERSION}.tgz"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "vendor" / "three"
ADDONS = [
    "loaders/GLTFLoader.js",
    "libs/meshopt_decoder.module.js",
    "postprocessing/EffectComposer.js",
    "postprocessing/RenderPass.js",
    "postprocessing/UnrealBloomPass.js",
    "postprocessing/ShaderPass.js",
    "postprocessing/OutputPass.js",
    "utils/SkeletonUtils.js",
]
IMPORT = re.compile(r"""from\s*['"](\.[^'"]+)['"]""")


def normalize(path: str) -> str:
    parts: list[str] = []
    for part in path.split("/"):
        if part == "..":
            parts.pop()
        elif part != ".":
            parts.append(part)
    return "/".join(parts)


def main() -> None:
    with urllib.request.urlopen(TARBALL, timeout=120) as resp:
        data = resp.read()
    files: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.startswith("package/"):
                files[member.name[len("package/"):]] = tar.extractfile(member).read()

    core = [f for f in files if f.startswith("build/three.core")]
    if core:
        raise SystemExit(f"unexpected core split: {core}")

    todo, seen = [f"examples/jsm/{a}" for a in ADDONS], set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        if path not in files:
            raise SystemExit(f"missing in package: {path}")
        seen.add(path)
        for rel in IMPORT.findall(files[path].decode("utf-8")):
            todo.append(normalize(f"{Path(path).parent.as_posix()}/{rel}"))

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "addons").mkdir(parents=True)
    (OUT / "three.module.min.js").write_bytes(files["build/three.module.min.js"])
    (OUT / "LICENSE").write_bytes(files["LICENSE"])
    for path in sorted(seen):
        target = OUT / "addons" / path[len("examples/jsm/"):]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(files[path])
    total = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"three {VERSION}: {len(seen)} addon files, {total / 1024:.0f} KB in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
