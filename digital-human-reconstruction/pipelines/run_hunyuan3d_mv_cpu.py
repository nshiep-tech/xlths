"""Stage 3 (no GPU): Hunyuan3D-2mv-turbo shape generation on CPU in bfloat16.

Shape only, no texture. Usage:
  run_hunyuan3d_mv_cpu.py --code <Hunyuan3D-2 checkout> --weights <dir with config.yaml + model.fp16.safetensors>
"""
import argparse, json, resource, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--code", required=True); ap.add_argument("--weights", required=True)
ap.add_argument("--seed", type=int, default=12345); ap.add_argument("--steps", type=int, default=5)
ap.add_argument("--octree", type=int, default=256)
ap.add_argument("--side-tag", default="left", choices=["left", "right"], help="slot for the body_left image")
ap.add_argument("--subject", default="body", choices=["body", "head"])
ap.add_argument("--reuse-latent", action="store_true", help="decode the saved latent only")
a = ap.parse_args()
sys.path.append(a.code)
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline  # noqa: E402

T = {}; t = time.time()
def lap(k):
    global t
    T[k] = round(time.time() - t, 1); t = time.time(); print(k, T[k], flush=True)

pipe = Hunyuan3DDiTFlowMatchingPipeline.from_single_file(
    f"{a.weights}/model.fp16.ckpt", f"{a.weights}/config.yaml", device="cpu", dtype=torch.bfloat16, use_safetensors=True)
pipe.vae.enable_flashvdm_decoder(enabled=True, adaptive_kv_selection=True, topk_mode="mean", mc_algo="mc"); lap("load_s")
V = ROOT / "assets/generated_views"
im = {"front": "body_front", a.side_tag: "body_left", "back": "body_back"} if a.subject == "body" else \
     {"front": "head_front", a.side_tag: "head_left"}   # head_back is skipped: its matte lost the neck
out = ROOT / "outputs/hunyuan3d_mv"; out.mkdir(parents=True, exist_ok=True)
latf = out / f"latent_{a.subject}_s{a.seed}_{a.side_tag}.pt"
if a.reuse_latent:
    lat = torch.load(latf, weights_only=True)
else:
    lat = pipe(image={k: Image.open(V / f"{f}.png") for k, f in im.items()}, num_inference_steps=a.steps,
               generator=torch.manual_seed(a.seed), output_type="latent"); lap("diffusion_s")
    torch.save(lat, latf)
del pipe.model, pipe.conditioner        # free RAM; decode in float32 (marching cubes cannot take bf16)
pipe.vae.float(); lat = lat.float()
with torch.inference_mode():
    mesh = pipe._export(lat, "trimesh", 1.01, 0.0, 20000, a.octree, "mc")[0]
lap("decode_s")
name = f"shape_{a.subject}_s{a.seed}_o{a.octree}_{a.side_tag}.glb"
mesh.export(out / name)
rec = dict(model="hunyuan3d_2mv_turbo_cpu", ok=True, seed=a.seed, steps=a.steps, octree=a.octree, reused_latent=a.reuse_latent, inputs=im, file=name,
           vertices=len(mesh.vertices), faces=len(mesh.faces), extents=[round(float(x), 3) for x in mesh.extents],
           timing=T, peak_rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1),
           end=datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"))
with open(ROOT / "outputs/runs.jsonl", "a") as fh: fh.write(json.dumps(rec) + "\n")
print(json.dumps(rec, indent=1))
